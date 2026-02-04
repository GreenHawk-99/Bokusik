import pytest
from unittest.mock import patch

def test_music_route(client):
    """Simulate sending a POST request to the /api/music endpoint."""
    with patch('bokusik.services.discord_rpc.discord_rpc_service.update_presence') as mock_update:
        mock_update.return_value = {"status": "success", "message": "Updated"}
        
        # Test the route with valid data
        response = client.post("/api/music", json={"song": "Song Title", "artist": "Artist Name"})
        assert response.status_code == 200
        response_data = response.get_json()
        assert response_data["status"] == "success"
        mock_update.assert_called_once()

def test_music_route_invalid_data(client):
    """Test the route with no data (should return an error)."""
    response = client.post("/api/music", json={})
    assert response.status_code == 400
    response_data = response.get_json()
    assert response_data["status"] == "error"

def test_music_route_error_handling(client):
    """Test the route when discord service returns error."""
    with patch('bokusik.services.discord_rpc.discord_rpc_service.update_presence') as mock_update:
        mock_update.return_value = {"status": "error", "message": "Discord error"}
        
        response = client.post("/api/music", json={"song": "Song Title"})
        assert response.status_code == 500
        response_data = response.get_json()
        assert response_data["status"] == "error"

def test_auth_routes(client):
    """Test health and version routes."""
    response = client.get("/auth/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"
    
    response = client.get("/auth/version")
    assert response.status_code == 200
    assert "version" in response.get_json()
