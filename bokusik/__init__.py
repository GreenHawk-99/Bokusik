import logging
from flask import Flask
from flask_cors import CORS
from bokusik.routes import init_routes
from bokusik.utils.config import Config

"""
Bokusik Package Initialization.
This module sets up the Flask application, configures Cross-Origin Resource Sharing (CORS),
and initializes the application routes.
"""

__version__ = "1.0.0"

def create_app(config_class=Config):
    """
    Create and configure an instance of the Flask application.
    
    Args:
        config_class: The configuration class to use (defaults to Config from bokusik.utils.config).
        
    Returns:
        A configured Flask app instance.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure logs go to the console in dev (and that INFO logs are shown)
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(levelname)s: %(message)s",
        )
    else:
        root_logger.setLevel(logging.INFO)

    # Keep werkzeug request logs visible too
    logging.getLogger("werkzeug").setLevel(logging.INFO)

    # Enable CORS (Cross-Origin Resource Sharing)
    # This allows the browser extension (running on youtube.com) to send data 
    # to this local server (running on 127.0.0.1).
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "https://www.youtube.com",
                    "https://music.youtube.com",
                ],
                "methods": ["POST", "OPTIONS"],
                "allow_headers": ["Content-Type"],
            }
        },
    )

    # Initialize all application routes (defined in bokusik/routes/)
    init_routes(app)

    logging.info(f"Bokusik v{__version__} started.")
    return app