# schemas.py
from db import db
from models import User, MealPlan, Recipe, Ingredient, RecipeIngredient
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from marshmallow import fields, validate, Schema, ValidationError

# Auto schemas for output (serialization). Use sqla_session for load/dump if needed.
class RecipeIngredientSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = RecipeIngredient
        sqla_session = db.session
        include_fk = True
        include_relationships = True
        load_instance = True

    # nested ingredient for responses (id + name)
    ingredient = fields.Nested(lambda: IngredientSchema(only=("id", "name")), dump_only=True)
    quantity = fields.Float(required=True, validate=validate.Range(min=0.000001))
    unit = fields.String(required=True, validate=validate.Length(min=1))

class IngredientSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Ingredient
        sqla_session = db.session
        include_relationships = True
        load_instance = True

class RecipeSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Recipe
        sqla_session = db.session
        include_relationships = True
        load_instance = True

    recipe_ingredients = fields.Nested(RecipeIngredientSchema, many=True, exclude=("recipe",))

class MealPlanSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = MealPlan
        sqla_session = db.session
        include_relationships = True
        load_instance = True

    recipes = fields.Nested(RecipeSchema, many=True, exclude=("mealplan",))

class UserSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = User
        sqla_session = db.session
        include_relationships = True
        load_instance = True

    email = fields.Email(required=True)
    mealplans = fields.Nested(MealPlanSchema, many=True, exclude=("user",))


# --- Input validation schemas (for incoming JSON) ---
from marshmallow import validates_schema

class IngredientItemSchema(Schema):
    # each ingredient item must contain either ingredient_id or name
    ingredient_id = fields.Integer(required=False)
    name = fields.String(required=False, validate=validate.Length(min=1))
    quantity = fields.Float(required=True, validate=validate.Range(min=0.000001))
    unit = fields.String(required=True, validate=validate.Length(min=1))

    @validates_schema
    def require_id_or_name(self, data, **kwargs):
        if "ingredient_id" not in data and "name" not in data:
            raise ValidationError("Each ingredient must include either 'ingredient_id' or 'name'.")

class RecipeCreateSchema(Schema):
    title = fields.String(required=True, validate=validate.Length(min=3))
    description = fields.String(required=False, allow_none=True)
    mealplan_id = fields.Integer(required=False, allow_none=True)
    ingredients = fields.List(fields.Nested(IngredientItemSchema), required=True, validate=validate.Length(min=1))

class UserCreateSchema(Schema):
    username = fields.String(required=True, validate=validate.Length(min=3))
    email = fields.Email(required=True)

class MealPlanCreateSchema(Schema):
    title = fields.String(required=True, validate=validate.Length(min=3))
    user_id = fields.Integer(required=True)

class IngredientCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1))
    type = fields.String(required=False, allow_none=True)

