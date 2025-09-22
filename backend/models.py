# models.py
from db import db

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    mealplans = db.relationship("MealPlan", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.username}>"

class MealPlan(db.Model):
    __tablename__ = "mealplans"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    user = db.relationship("User", back_populates="mealplans")
    recipes = db.relationship("Recipe", back_populates="mealplan", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<MealPlan {self.title}>"

class Recipe(db.Model):
    __tablename__ = "recipes"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    mealplan_id = db.Column(db.Integer, db.ForeignKey("mealplans.id"), nullable=True)

    mealplan = db.relationship("MealPlan", back_populates="recipes")
    recipe_ingredients = db.relationship("RecipeIngredient", back_populates="recipe", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Recipe {self.title}>"

class Ingredient(db.Model):
    __tablename__ = "ingredients"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    type = db.Column(db.String(80), nullable=True)

    recipe_ingredients = db.relationship("RecipeIngredient", back_populates="ingredient", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Ingredient {self.name}>"

class RecipeIngredient(db.Model):
    __tablename__ = "recipe_ingredients"
    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    ingredient_id = db.Column(db.Integer, db.ForeignKey("ingredients.id"), nullable=False)

    # user-submittable attributes required by the spec:
    quantity = db.Column(db.Float, nullable=False)   # e.g., 1.5
    unit = db.Column(db.String(50), nullable=False)  # e.g., "cups", "grams"

    recipe = db.relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = db.relationship("Ingredient", back_populates="recipe_ingredients")

    def __repr__(self):
        return f"<RecipeIngredient recipe={self.recipe_id} ingredient={self.ingredient_id} {self.quantity}{self.unit}>"
