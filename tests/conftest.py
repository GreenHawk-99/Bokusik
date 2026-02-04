import pytest
from bokusik import create_app
from bokusik.utils.config import Config


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = 'test-secret'


@pytest.fixture
def app():
    """Set up the application instance for testing."""
    app = create_app(TestConfig)
    return app

@pytest.fixture
def client(app):
    """A test client for the app."""
    with app.test_client() as client:
        yield client
