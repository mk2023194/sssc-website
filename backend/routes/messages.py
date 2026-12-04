from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_, and_
from extensions import db
from models import User, DirectMessage, utcnow

messages_bp = Blueprint("messages", __name__)


def current_student():
    try:
        user = db.session.get(User, int(get_jwt_identity()))
    except (TypeError, ValueError):
        return None
    return user if user and user.role == "student" else None


def student_target(user_id):
    user = db.session.get(User, user_id)
    return user if user and user.role == "student" else None


@messages_bp.get("/contacts")
@jwt_required()
def contacts():
    user = current_student()
    if not user:
        return jsonify(error="Student account required."), 403
    people = User.query.filter(User.role == "student", User.id != user.id).order_by(User.full_name.asc()).limit(250).all()
    return jsonify(contacts=[{"id": p.id, "full_name": p.full_name, "university": p.university, "country": p.country} for p in people])


@messages_bp.get("/conversations")
@jwt_required()
def conversations():
    user = current_student()
    if not user:
        return jsonify(error="Student account required."), 403
    messages = DirectMessage.query.filter(
        or_(DirectMessage.sender_id == user.id, DirectMessage.recipient_id == user.id)
    ).order_by(DirectMessage.created_at.desc()).limit(1000).all()
    latest = {}
    unread = {}
    for msg in messages:
        other_id = msg.recipient_id if msg.sender_id == user.id else msg.sender_id
        if other_id not in latest:
            other = msg.recipient if msg.sender_id == user.id else msg.sender
            latest[other_id] = {
                "user": {"id": other.id, "full_name": other.full_name, "university": other.university},
                "last_message": {"body": msg.body, "created_at": msg.created_at.isoformat(), "sender_id": msg.sender_id}
            }
        if msg.recipient_id == user.id and not msg.is_read:
            unread[other_id] = unread.get(other_id, 0) + 1
    items = []
    for other_id, item in latest.items():
        item["unread_count"] = unread.get(other_id, 0)
        items.append(item)
    return jsonify(conversations=items)


@messages_bp.get("/<int:other_user_id>")
@jwt_required()
def conversation(other_user_id):
    user = current_student()
    if not user:
        return jsonify(error="Student account required."), 403
    other = student_target(other_user_id)
    if not other or other.id == user.id:
        return jsonify(error="Student not found."), 404
    messages = DirectMessage.query.filter(
        or_(
            and_(DirectMessage.sender_id == user.id, DirectMessage.recipient_id == other.id),
            and_(DirectMessage.sender_id == other.id, DirectMessage.recipient_id == user.id)
        )
    ).order_by(DirectMessage.created_at.asc()).limit(500).all()
    now = utcnow()
    changed = False
    for msg in messages:
        if msg.recipient_id == user.id and not msg.is_read:
            msg.is_read = True
            msg.read_at = now
            changed = True
    if changed:
        db.session.commit()
    return jsonify(
        user={"id": other.id, "full_name": other.full_name, "university": other.university},
        messages=[m.to_dict() for m in messages]
    )


@messages_bp.post("/<int:other_user_id>")
@jwt_required()
def send_message(other_user_id):
    user = current_student()
    if not user:
        return jsonify(error="Student account required."), 403
    other = student_target(other_user_id)
    if not other or other.id == user.id:
        return jsonify(error="Student not found."), 404
    body = ((request.get_json(silent=True) or {}).get("body") or "").strip()
    if not body:
        return jsonify(error="Write a message before sending."), 400
    if len(body) > 4000:
        return jsonify(error="Messages must be 4,000 characters or fewer."), 400
    msg = DirectMessage(sender_id=user.id, recipient_id=other.id, body=body)
    db.session.add(msg)
    db.session.commit()
    return jsonify(message=msg.to_dict()), 201
