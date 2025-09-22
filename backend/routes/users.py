# routes/users.py
from flask import Blueprint, request, jsonify
from db import db
from models import User
from schemas import UserSchema, UserCreateSchema
from sqlalchemy.exc import IntegrityError

bp = Blueprint("users", __name__, url_prefix="/users")

user_schema = UserSchema()
users_schema = UserSchema(many=True)

@bp.route("", methods=["GET"])
def list_users():
    users = User.query.all()
    return jsonify(users_schema.dump(users)), 200

@bp.route("", methods=["POST"])
def create_user():
    payload = request.get_json() or {}
    errors = UserCreateSchema().validate(payload)
    if errors:
        return jsonify(errors), 400

    username = payload["username"].strip()
    email = payload["email"].strip().lower()
    user = User(username=username, email=email)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        return jsonify({"error": "username or email already exists"}), 400
    return jsonify(user_schema.dump(user)), 201

@bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user_schema.dump(user)), 200
