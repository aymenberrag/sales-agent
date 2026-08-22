from flask import Flask, jsonify

from app.config import Config
from app.extensions import db, cors


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Extensions
    db.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGIN"]}},
        supports_credentials=True,
    )

    # Ensure models are registered with SQLAlchemy metadata.
    from app import models as _models  # noqa: F401

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "service": "sales-agent-backend",
                "ai_provider": app.config.get("AI_PROVIDER"),
            }
        )

    # --- Blueprints ---
    from app.routes.auth import auth_bp
    from app.routes.stores import stores_bp
    from app.routes.categories import categories_bp
    from app.routes.products import products_bp
    from app.routes.customers import customers_bp
    from app.routes.orders import orders_bp
    from app.routes.sales import sales_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.agent import agent_bp, conversations_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(stores_bp, url_prefix="/api/stores")
    app.register_blueprint(categories_bp, url_prefix="/api/categories")
    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(customers_bp, url_prefix="/api/customers")
    app.register_blueprint(orders_bp, url_prefix="/api/orders")
    app.register_blueprint(sales_bp, url_prefix="/api/sales")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(agent_bp, url_prefix="/api/agent")
    app.register_blueprint(conversations_bp, url_prefix="/api/conversations")

    # Centralized error handlers so the frontend always gets clean JSON.
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found."}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error."}), 500

    return app
