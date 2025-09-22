# app.py
import os
from flask import Flask, jsonify
from dotenv import load_dotenv
from db import db
from flask_cors import CORS
from marshmallow import ValidationError

load_dotenv()  # read .env if present

def create_app():
    app = Flask(__name__, static_folder=None)

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL", "sqlite:///recipes.db")

    # init extensions
    db.init_app(app)
    CORS(app)

    # register blueprints (import after db.init_app to avoid circulars)
    from routes.users import bp as users_bp
    from routes.mealplans import bp as mealplans_bp
    from routes.ingredients import bp as ingredients_bp
    from routes.recipes import bp as recipes_bp

    app.register_blueprint(users_bp)
    app.register_blueprint(mealplans_bp)
    app.register_blueprint(ingredients_bp)
    app.register_blueprint(recipes_bp)

    # handy global error handlers
    @app.errorhandler(ValidationError)
    def handle_marshmallow(err):
        return jsonify(err.messages), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "not found"}), 404

    return app

if __name__ == "__main__":
    _app = create_app()
    # allow direct run with `python app.py`
    _app.run(host="127.0.0.1", port=5000, debug=True)
