from flask import Blueprint, request, jsonify, g

from app.extensions import db
from app.models import User, Store
from app.services.auth_service import generate_token, login_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    store_name = (data.get("store_name") or "").strip() or "My Store"

    if not name or not email or not password:
        return jsonify({"error": "name, email, and password are required."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    # Create a store for this user (multi-store-ready: a user could later
    # belong to / switch between several stores).
    store = Store(name=store_name, store_type="clothing", currency="DZD")
    db.session.add(store)
    db.session.flush()

    user = User(name=name, email=email, store_id=store.id)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = generate_token(user)
    return jsonify({"token": token, "user": user.to_dict(), "store": store.to_dict()}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401

    token = generate_token(user)
    return jsonify({"token": token, "user": user.to_dict()})


@auth_bp.post("/logout")
@login_required
def logout():
    # Stateless JWT: logout is handled client-side by discarding the token.
    return jsonify({"success": True})


@auth_bp.get("/me")
@login_required
def me():
    return jsonify({"user": g.current_user.to_dict()})
