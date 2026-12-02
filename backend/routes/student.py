from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import IntegrityError
from extensions import db
from models import User, Listing, Event, SavedListing, EventRegistration

student_bp = Blueprint("student", __name__)


def signed_in_student():
    """Return the authenticated account, or None if its token is stale."""
    identity = get_jwt_identity()
    try:
        user_id = int(identity)
    except (TypeError, ValueError):
        return None
    return db.session.get(User, user_id)


def missing_account():
    return jsonify(error="Account not found. Please sign in again."), 404


@student_bp.get("/dashboard")
@jwt_required()
def dashboard():
    user = signed_in_student()
    if not user:
        return missing_account()
    saved = SavedListing.query.filter_by(user_id=user.id).order_by(SavedListing.created_at.desc()).all()
    registrations = EventRegistration.query.filter_by(user_id=user.id).order_by(EventRegistration.created_at.desc()).all()
    return jsonify(
        user=user.public_dict(),
        saved_listings=[item.to_dict() for item in saved],
        event_registrations=[item.to_dict() for item in registrations]
    )


@student_bp.get("/saved")
@jwt_required()
def saved_listings():
    user = signed_in_student()
    if not user:
        return missing_account()
    items = SavedListing.query.filter_by(user_id=user.id).order_by(SavedListing.created_at.desc()).all()
    return jsonify(items=[item.to_dict() for item in items])


@student_bp.post("/saved/<int:listing_id>")
@jwt_required()
def save_listing(listing_id):
    user = signed_in_student()
    if not user:
        return missing_account()
    listing = db.session.get(Listing, listing_id)
    if not listing or listing.status != "published":
        return jsonify(error="Published listing not found."), 404
    existing = SavedListing.query.filter_by(user_id=user.id, listing_id=listing.id).first()
    if existing:
        return jsonify(message="Listing is already saved.", item=existing.to_dict())
    item = SavedListing(user_id=user.id, listing_id=listing.id)
    db.session.add(item)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        existing = SavedListing.query.filter_by(user_id=user.id, listing_id=listing.id).first()
        if existing:
            return jsonify(message="Listing is already saved.", item=existing.to_dict())
        raise
    return jsonify(message="Listing saved.", item=item.to_dict()), 201


@student_bp.delete("/saved/<int:listing_id>")
@jwt_required()
def unsave_listing(listing_id):
    user = signed_in_student()
    if not user:
        return missing_account()
    item = SavedListing.query.filter_by(user_id=user.id, listing_id=listing_id).first()
    if not item:
        return jsonify(error="Saved listing not found."), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify(message="Listing removed from saved items.")


@student_bp.get("/registrations")
@jwt_required()
def registrations():
    user = signed_in_student()
    if not user:
        return missing_account()
    items = EventRegistration.query.filter_by(user_id=user.id).order_by(EventRegistration.created_at.desc()).all()
    return jsonify(registrations=[item.to_dict() for item in items])


@student_bp.post("/events/<int:event_id>/register")
@jwt_required()
def register_event(event_id):
    user = signed_in_student()
    if not user:
        return missing_account()
    event = db.session.get(Event, event_id)
    if not event or event.status != "published":
        return jsonify(error="Published event not found."), 404
    existing = EventRegistration.query.filter_by(user_id=user.id, event_id=event.id).first()
    if existing:
        return jsonify(message="You are already registered for this event.", registration=existing.to_dict())
    item = EventRegistration(user_id=user.id, event_id=event.id)
    db.session.add(item)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        existing = EventRegistration.query.filter_by(user_id=user.id, event_id=event.id).first()
        if existing:
            return jsonify(message="You are already registered for this event.", registration=existing.to_dict())
        raise
    return jsonify(message="Event registration confirmed.", registration=item.to_dict()), 201


@student_bp.delete("/events/<int:event_id>/register")
@jwt_required()
def cancel_event_registration(event_id):
    user = signed_in_student()
    if not user:
        return missing_account()
    item = EventRegistration.query.filter_by(user_id=user.id, event_id=event_id).first()
    if not item:
        return jsonify(error="Event registration not found."), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify(message="Event registration cancelled.")
