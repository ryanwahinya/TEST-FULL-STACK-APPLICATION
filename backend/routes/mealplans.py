# routes/mealplans.py
from flask import Blueprint, request, jsonify
from db import db
from models import MealPlan, User
from schemas import MealPlanSchema, MealPlanCreateSchema
from sqlalchemy.exc import IntegrityError

bp = Blueprint("mealplans", __name__, url_prefix="/mealplans")

mealplan_schema = MealPlanSchema()
mealplans_schema = MealPlanSchema(many=True)

@bp.route("", methods=["GET"])
def list_mealplans():
    mps = MealPlan.query.all()
    return jsonify(mealplans_schema.dump(mps)), 200

@bp.route("", methods=["POST"])
def create_mealplan():
    payload = request.get_json() or {}
    errors = MealPlanCreateSchema().validate(payload)
    if errors:
        return jsonify(errors), 400

    user = User.query.get(payload["user_id"])
    if not user:
        return jsonify({"error": "user_id not found"}), 400

    mp = MealPlan(title=payload["title"].strip(), user=user)
    db.session.add(mp)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "could not create meal plan"}), 400

    return jsonify(mealplan_schema.dump(mp)), 201

@bp.route("/<int:mp_id>", methods=["GET"])
def get_mealplan(mp_id):
    mp = MealPlan.query.get_or_404(mp_id)
    return jsonify(mealplan_schema.dump(mp)), 200
