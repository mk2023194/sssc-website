from datetime import date, datetime
from functools import wraps
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, Listing, Event, ContactMessage, Post, SavedListing, EventRegistration

admin_bp = Blueprint("admin", __name__)

def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user = db.session.get(User, int(get_jwt_identity()))
        if not user or user.role != "admin":
            return jsonify(error="Administrator access required."), 403
        return fn(*args, **kwargs)
    return wrapper

@admin_bp.get("/dashboard")
@admin_required
def dashboard():
    return jsonify(users=User.query.count(),
                   scholarships=Listing.query.filter_by(kind="scholarship", status="published").count(),
                   scholarship_review=Listing.query.filter_by(kind="scholarship", status="pending_review").count(),
                   opportunities=Listing.query.filter_by(kind="opportunity", status="published").count(),
                   events=Event.query.count(), contact_messages=ContactMessage.query.count(), posts=Post.query.count())

@admin_bp.get("/users")
@admin_required
def users():
    """Searchable, paginated directory of student and administrator accounts."""
    from sqlalchemy import or_, func

    query = User.query
    search = (request.args.get("q") or "").strip()
    role = (request.args.get("role") or "").strip().lower()
    country = (request.args.get("country") or "").strip()

    if search:
        pattern = "%%%s%%" % search
        query = query.filter(or_(
            User.full_name.ilike(pattern),
            User.email.ilike(pattern),
            User.country.ilike(pattern),
            User.university.ilike(pattern),
            User.course.ilike(pattern),
        ))
    if role in ("student", "moderator", "admin"):
        query = query.filter(User.role == role)
    if country:
        query = query.filter(User.country == country)

    total = query.count()
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 25, type=int), 1), 100)
    pages = max((total + per_page - 1) // per_page, 1)
    page = min(page, pages)
    users_page = query.order_by(User.created_at.desc(), User.id.desc()).offset((page - 1) * per_page).limit(per_page).all()
    countries = [row[0] for row in db.session.query(User.country).filter(
        User.country.isnot(None), User.country != ""
    ).distinct().order_by(User.country.asc()).all()]

    role_counts = dict(db.session.query(User.role, func.count(User.id)).group_by(User.role).all())
    return jsonify(
        users=[u.public_dict() for u in users_page],
        pagination={"page": page, "per_page": per_page, "total": total, "pages": pages},
        countries=countries,
        counts={"all": sum(role_counts.values()), "students": role_counts.get("student", 0),
                "moderators": role_counts.get("moderator", 0), "admins": role_counts.get("admin", 0)}
    )

@admin_bp.patch("/users/<int:user_id>/role")
@admin_required
def set_role(user_id):
    user = db.session.get(User, user_id)
    role = (request.get_json(silent=True) or {}).get("role")
    if not user or role not in ("student", "admin", "moderator"):
        return jsonify(error="User not found or role is invalid."), 400
    acting_admin_id = int(get_jwt_identity())
    if user.id == acting_admin_id and role != "admin":
        return jsonify(error="You cannot remove your own administrator access."), 400
    if user.role == "admin" and role != "admin":
        remaining_admins = User.query.filter_by(role="admin").count()
        if remaining_admins <= 1:
            return jsonify(error="The last administrator cannot be demoted. Promote another administrator first."), 409
    user.role = role
    db.session.commit()
    return jsonify(user=user.public_dict())

@admin_bp.post("/listings")
@admin_required
def create_listing():
    data = request.get_json(silent=True) or {}
    kind = data.get("kind")
    title, description = (data.get("title") or "").strip(), (data.get("description") or "").strip()
    if kind not in ("scholarship", "opportunity") or not title or not description:
        return jsonify(error="Kind, title and description are required."), 400
    deadline = None
    if data.get("deadline"):
        try: deadline = date.fromisoformat(data["deadline"])
        except ValueError: return jsonify(error="Deadline must use YYYY-MM-DD."), 400
    from urllib.parse import urlparse
    source_url = (data.get("source_url") or "").strip()
    application_url = (data.get("application_url") or "").strip() or None
    for label, candidate in (("Source", source_url), ("Application", application_url)):
        if candidate and (urlparse(candidate).scheme != "https" or not urlparse(candidate).hostname):
            return jsonify(error=f"{label} URL must be a valid HTTPS address."), 400
    # Scholarship submissions stay in review until the verification checklist is completed.
    item = Listing(kind=kind, title=title, description=description,
                   organization=data.get("organization"), country=data.get("country"),
                   application_url=application_url, deadline=deadline,
                   source_url=source_url or None,
                   status="pending_review" if kind == "scholarship" else "published")
    db.session.add(item); db.session.commit()
    return jsonify(item=item.to_dict()), 201

@admin_bp.patch("/listings/<int:item_id>")
@admin_required
def update_listing(item_id):
    from urllib.parse import urlparse
    item = db.session.get(Listing, item_id)
    if not item: return jsonify(error="Listing not found."), 404
    data = request.get_json(silent=True) or {}
    allowed = ("title", "organization", "description", "country", "application_url",
               "source_url", "eligibility_summary", "funding_type", "funding_details",
               "application_status", "verification_notes")
    for field in allowed:
        if field in data:
            setattr(item, field, data[field])
    if "deadline" in data:
        try:
            item.deadline = date.fromisoformat(data["deadline"]) if data["deadline"] else None
        except (TypeError, ValueError):
            return jsonify(error="Deadline must use YYYY-MM-DD."), 400
    if "application_url" in data and item.application_url:
        parsed = urlparse(item.application_url)
        if parsed.scheme != "https" or not parsed.hostname:
            return jsonify(error="Application URL must be a valid HTTPS address."), 400
    if "source_url" in data and item.source_url:
        parsed = urlparse(item.source_url)
        if parsed.scheme != "https" or not parsed.hostname:
            return jsonify(error="Official source URL must be a valid HTTPS address."), 400
    verification_fields = {"source_url", "eligibility_summary", "funding_type", "funding_details",
                           "application_url", "application_status", "deadline"}
    verification_data_changed = bool(verification_fields.intersection(data.keys()))
    if verification_data_changed and "verification_checks" not in data:
        item.official_source_checked = False
        item.eligibility_checked = False
        item.funding_checked = False
        item.deadline_checked = False
        item.application_link_checked = False
        item.verification_status = "pending"
        item.verified_by = None
        item.verified_at = None
        if item.status == "published" and data.get("status") != "published":
            item.status = "pending_review"
    if "verification_checks" in data:
        checks = data.get("verification_checks") or {}
        fields = {
            "official_source_checked": "official_source",
            "eligibility_checked": "eligibility",
            "funding_checked": "funding",
            "deadline_checked": "deadline",
            "application_link_checked": "application_link",
        }
        for field, key in fields.items():
            setattr(item, field, checks.get(key) is True)
    requested_status = data.get("status")
    if requested_status:
        if requested_status not in ("pending_review", "published", "rejected", "expired"):
            return jsonify(error="Invalid listing status."), 400
        if requested_status == "published" and item.kind == "scholarship":
            required_checks = (
                item.official_source_checked, item.eligibility_checked,
                item.funding_checked, item.deadline_checked, item.application_link_checked
            )
            if not all(required_checks):
                return jsonify(error="Complete all five verification checks before publishing."), 400
            if not item.source_url or not item.eligibility_summary or not item.funding_details:
                return jsonify(error="Add the official source, South Sudanese eligibility summary and funding details before publishing."), 400
            if item.funding_type not in ("fully_funded", "partially_funded", "tuition_only", "stipend_only", "other"):
                return jsonify(error="Select a confirmed funding type."), 400
            if item.application_status not in ("open", "upcoming", "closed"):
                return jsonify(error="Confirm whether applications are open, upcoming or closed."), 400
            if item.application_url:
                parsed = urlparse(item.application_url)
                if parsed.scheme != "https" or not parsed.hostname:
                    return jsonify(error="The application URL must be a valid HTTPS address."), 400
            item.verification_status = "verified"
            item.verified_by = int(get_jwt_identity())
            item.verified_at = datetime.now().astimezone()
        elif requested_status == "rejected":
            item.verification_status = "rejected"
            item.verified_by = int(get_jwt_identity())
            item.verified_at = datetime.now().astimezone()
        item.status = requested_status
    db.session.commit()
    return jsonify(item=item.to_dict())

@admin_bp.post("/events")
@admin_required
def create_event():
    data = request.get_json(silent=True) or {}
    try: event_date = datetime.fromisoformat(data.get("event_date", "").replace("Z", "+00:00"))
    except ValueError: return jsonify(error="event_date must be an ISO 8601 date-time."), 400
    title, description = (data.get("title") or "").strip(), (data.get("description") or "").strip()
    if not title or not description: return jsonify(error="Title and description are required."), 400
    item = Event(title=title, description=description, event_date=event_date,
                 location=data.get("location"), registration_url=data.get("registration_url"))
    db.session.add(item); db.session.commit()
    return jsonify(event=item.to_dict()), 201

@admin_bp.get("/contact-messages")
@admin_required
def contact_messages():
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(250).all()
    return jsonify(messages=[{"id":m.id,"name":m.name,"email":m.email,"subject":m.subject,
                              "message":m.message,"created_at":m.created_at.isoformat()} for m in messages])


@admin_bp.get("/listings")
@admin_required
def all_listings():
    items = Listing.query.order_by(Listing.created_at.desc()).limit(500).all()
    return jsonify(items=[x.to_dict() for x in items])

@admin_bp.delete("/listings/<int:item_id>")
@admin_required
def delete_listing(item_id):
    item = db.session.get(Listing, item_id)
    if not item:
        return jsonify(error="Listing not found."), 404
    SavedListing.query.filter_by(listing_id=item.id).delete(synchronize_session=False)
    db.session.delete(item)
    db.session.commit()
    return jsonify(message="Listing deleted.")

@admin_bp.get("/events")
@admin_required
def all_events():
    items = Event.query.order_by(Event.event_date.desc()).limit(500).all()
    return jsonify(events=[x.to_dict() for x in items])

@admin_bp.delete("/events/<int:event_id>")
@admin_required
def delete_event(event_id):
    item = db.session.get(Event, event_id)
    if not item:
        return jsonify(error="Event not found."), 404
    EventRegistration.query.filter_by(event_id=item.id).delete(synchronize_session=False)
    db.session.delete(item)
    db.session.commit()
    return jsonify(message="Event deleted.")

@admin_bp.get("/posts")
@admin_required
def all_posts():
    items = Post.query.order_by(Post.created_at.desc()).limit(300).all()
    return jsonify(posts=[p.to_dict() for p in items])

@admin_bp.delete("/posts/<int:post_id>")
@admin_required
def delete_post(post_id):
    item = db.session.get(Post, post_id)
    if not item:
        return jsonify(error="Post not found."), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify(message="Post deleted.")
