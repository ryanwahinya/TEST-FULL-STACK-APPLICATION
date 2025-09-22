# routes/ingredients.py
from flask import Blueprint, request, jsonify
from db import db
from models import Ingredient
from schemas import IngredientSchema, IngredientCreateSchema
from sqlalchemy.exc import IntegrityError

bp = Blueprint("ingredients", __name__, url_prefix="/ingredients")

ingredient_schema = IngredientSchema()
ingredients_schema = IngredientSchema(many=True)

@bp.route("", methods=["GET"])
def list_ingredients():
    items = Ingredient.query.order_by(Ingredient.name).all()
    return jsonify(ingredients_schema.dump(items)), 200

@bp.route("", methods=["POST"])
def create_ingredient():
    payload = request.get_json() or {}
    errors = IngredientCreateSchema().validate(payload)
    if errors:
        return jsonify(errors), 400

    name = payload["name"].strip()
    type_ = payload.get("type", None)
    existing = Ingredient.query.filter(Ingredient.name.ilike(name)).first()
    if existing:
        return jsonify({"error": "ingredient with that name already exists", "ingredient": ingredient_schema.dump(existing)}), 400

    ing = Ingredient(name=name, type=type_)
    db.session.add(ing)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "could not create ingredient"}), 400

    return jsonify(ingredient_schema.dump(ing)), 201

@bp.route("/<int:ing_id>", methods=["GET"])
def get_ingredient(ing_id):
    ing = Ingredient.query.get_or_404(ing_id)
    return jsonify(ingredient_schema.dump(ing)), 200
