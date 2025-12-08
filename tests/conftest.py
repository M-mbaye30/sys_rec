import pytest
from fastapi.testclient import TestClient
from main import app
from config.settings import TestingConfig

@pytest.fixture
def client():
    """
    Fixture pour le client de test FastAPI.
    """
    # Utiliser la configuration de test
    app.dependency_overrides = {}  # Réinitialiser les overrides si nécessaire
    
    with TestClient(app) as test_client:
        yield test_client
