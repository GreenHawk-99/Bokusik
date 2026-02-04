from bokusik.routes.auth import auth_bp
from bokusik.routes.music import music_bp


def init_routes(app):
    app.register_blueprint(music_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/auth")
