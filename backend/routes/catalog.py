from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Listing, Event, ContactMessage, User

catalog_bp = Blueprint("catalog", __name__)

def current_user():
    return db.session.get(User, int(get_jwt_identity()))

@catalog_bp.get("/scholarships")
def scholarships():
    items = Listing.query.filter_by(kind="scholarship", status="published").order_by(Listing.deadline.asc()).all()
    return jsonify(items=[x.to_dict() for x in items])

@catalog_bp.get("/opportunities")
def opportunities():
    items = Listing.query.filter_by(kind="opportunity", status="published").order_by(Listing.created_at.desc()).all()
    return jsonify(items=[x.to_dict() for x in items])

@catalog_bp.get("/events")
def events():
    items = Event.query.filter_by(status="published").order_by(Event.event_date.asc()).all()
    return jsonify(events=[x.to_dict() for x in items])

@catalog_bp.post("/contact")
def contact():
    data = request.get_json(silent=True) or {}
    name, email, message = (data.get("name") or "").strip(), (data.get("email") or "").strip(), (data.get("message") or "").strip()
    if not name or "@" not in email or not message:
        return jsonify(error="Name, valid email and message are required."), 400
    item = ContactMessage(name=name[:120], email=email[:255],
                          subject=(data.get("subject") or "")[:180], message=message)
    db.session.add(item)
    db.session.commit()
    return jsonify(message="Your message has been received."), 201
