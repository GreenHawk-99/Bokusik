from flask import Blueprint, jsonify

"""
Authentication and System routes.
Includes health checks and version information.
"""

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/health")
def health():
    """
    Health check endpoint.
    Used to verify that the server is running correctly.
    """
    return jsonify({"status": "ok", "service": "bokusik"}), 200

@auth_bp.route("/version")
def version():
    """
    Version check endpoint.
    Returns the current version of the Bokusik app.
    """
    from bokusik import __version__
    return jsonify({"version": __version__}), 200
