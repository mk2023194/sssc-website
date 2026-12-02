import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from sqlalchemy import func
from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__)

def valid_email(value):
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value or ""))

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if len(name) < 2 or not valid_email(email) or len(password) < 10:
        return jsonify(error="Provide a name, valid email, and password of at least 10 characters."), 400
    if User.query.filter(func.lower(User.email) == email).first():
        return jsonify(error="An account with this email already exists."), 409
    user = User(full_name=name, email=email, country=(data.get("country") or "").strip() or None, role="student")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return jsonify(message="Registration successful.", access_token=token, user=user.public_dict()), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    user = User.query.filter(func.lower(User.email) == email).first()
    if not user or not user.check_password(data.get("password") or ""):
        return jsonify(error="Invalid email or password."), 401
    return jsonify(access_token=create_access_token(identity=str(user.id)), user=user.public_dict())

@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify(error="Account not found."), 404
    return jsonify(user=user.public_dict())

@auth_bp.patch("/me")
@jwt_required()
def update_me():
    user = db.session.get(User, int(get_jwt_identity()))
    data = request.get_json(silent=True) or {}
    for field in ("full_name", "country", "university", "course", "bio"):
        if field in data:
            value = data[field]
            if field == "full_name" and len((value or "").strip()) < 2:
                return jsonify(error="Name must contain at least 2 characters."), 400
            setattr(user, field, value.strip() if isinstance(value, str) else value)
    db.session.commit()
    return jsonify(user=user.public_dict())


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify(error="Account not found."), 404
    data = request.get_json(silent=True) or {}
    current_password = data.get("current_password") or ""
    new_password = data.get("new_password") or ""
    if not user.check_password(current_password):
        return jsonify(error="Your current password is incorrect."), 400
    if len(new_password) < 10:
        return jsonify(error="Your new password must contain at least 10 characters."), 400
    user.set_password(new_password)
    db.session.commit()
    return jsonify(message="Password updated successfully. Please sign in again.")
