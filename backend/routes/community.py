from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Post, Comment

community_bp = Blueprint("community", __name__)

@community_bp.get("/posts")
def list_posts():
    posts = Post.query.order_by(Post.created_at.desc()).limit(100).all()
    return jsonify(posts=[p.to_dict() for p in posts])

@community_bp.post("/posts")
@jwt_required()
def create_post():
    data = request.get_json(silent=True) or {}
    title, body = (data.get("title") or "").strip(), (data.get("body") or "").strip()
    if not title or not body:
        return jsonify(error="Title and body are required."), 400
    post = Post(author_id=int(get_jwt_identity()), title=title[:180], body=body)
    db.session.add(post)
    db.session.commit()
    return jsonify(post=post.to_dict()), 201

@community_bp.post("/posts/<int:post_id>/comments")
@jwt_required()
def add_comment(post_id):
    post = db.session.get(Post, post_id)
    if not post:
        return jsonify(error="Post not found."), 404
    body = ((request.get_json(silent=True) or {}).get("body") or "").strip()
    if not body:
        return jsonify(error="Comment body is required."), 400
    comment = Comment(post_id=post.id, author_id=int(get_jwt_identity()), body=body)
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment=comment.to_dict()), 201

@community_bp.get("/posts/<int:post_id>/comments")
def list_comments(post_id):
    if not db.session.get(Post, post_id):
        return jsonify(error="Post not found."), 404
    comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.asc()).all()
    return jsonify(comments=[c.to_dict() for c in comments])
