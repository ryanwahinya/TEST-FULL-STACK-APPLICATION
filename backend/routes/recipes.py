# routes/recipes.py
from flask import Blueprint, request, jsonify
from db import db
from models import Recipe, Ingredient, RecipeIngredient, MealPlan
from schemas import RecipeSchema, RecipeCreateSchema
from sqlalchemy import func
from marshmallow import ValidationError

bp = Blueprint("recipes", __name__, url_prefix="/recipes")

recipe_schema = RecipeSchema()
recipes_schema = RecipeSchema(many=True)

@bp.route("", methods=["GET"])
def list_recipes():
    recipes = Recipe.query.all()
    return jsonify(recipes_schema.dump(recipes)), 200

@bp.route("", methods=["POST"])
def create_recipe():
    payload = request.get_json() or {}
    try:
        data = RecipeCreateSchema().load(payload)
    except ValidationError as err:
        return jsonify(err.messages), 400

    # optional mealplan check
    mp_id = data.get("mealplan_id")
    if mp_id is not None:
        mp = MealPlan.query.get(mp_id)
        if not mp:
            return jsonify({"error": "mealplan_id not found"}), 400

    recipe = Recipe(title=data["title"].strip(), description=data.get("description"), mealplan_id=data.get("mealplan_id"))
    db.session.add(recipe)
    db.session.flush()  # ensure recipe.id available for relationships

    # process ingredients list
    for item in data["ingredients"]:
        if "ingredient_id" in item and item["ingredient_id"] is not None:
            ing = Ingredient.query.get(item["ingredient_id"])
            if not ing:
                db.session.rollback()
                return jsonify({"error": f"ingredient_id {item['ingredient_id']} not found"}), 400
        else:
            # create or get by name (case-insensitive)
            name = item["name"].strip()
            ing = Ingredient.query.filter(func.lower(Ingredient.name) == name.lower()).first()
            if not ing:
                ing = Ingredient(name=name)
                db.session.add(ing)
                db.session.flush()

        ri = RecipeIngredient(recipe_id=recipe.id, ingredient_id=ing.id, quantity=item["quantity"], unit=item["unit"].strip())
        db.session.add(ri)

    db.session.commit()
    return jsonify(recipe_schema.dump(recipe)), 201

@bp.route("/<int:recipe_id>", methods=["GET"])
def get_recipe(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    return jsonify(recipe_schema.dump(recipe)), 200

@bp.route("/<int:recipe_id>", methods=["PUT"])
def update_recipe(recipe_id):
    payload = request.get_json() or {}
    try:
        data = RecipeCreateSchema().load(payload)
    except ValidationError as err:
        return jsonify(err.messages), 400

    recipe = Recipe.query.get_or_404(recipe_id)

    # update simple fields
    recipe.title = data["title"].strip()
    recipe.description = data.get("description")
    recipe.mealplan_id = data.get("mealplan_id")

    # clear existing recipe_ingredients
    for ri in list(recipe.recipe_ingredients):
        db.session.delete(ri)
    db.session.flush()

    # add new ingredients
    from sqlalchemy import func
    for item in data["ingredients"]:
        if "ingredient_id" in item and item["ingredient_id"] is not None:
            ing = Ingredient.query.get(item["ingredient_id"])
            if not ing:
                db.session.rollback()
                return jsonify({"error": f"ingredient_id {item['ingredient_id']} not found"}), 400
        else:
            name = item["name"].strip()
            ing = Ingredient.query.filter(func.lower(Ingredient.name) == name.lower()).first()
            if not ing:
                ing = Ingredient(name=name)
                db.session.add(ing)
                db.session.flush()

        ri = RecipeIngredient(recipe=recipe, ingredient=ing, quantity=item["quantity"], unit=item["unit"].strip())
        db.session.add(ri)

    db.session.commit()
    return jsonify(recipe_schema.dump(recipe)), 200

@bp.route("/<int:recipe_id>", methods=["DELETE"])
def delete_recipe(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    db.session.delete(recipe)
    db.session.commit()
    return jsonify({"message": "deleted"}), 200
