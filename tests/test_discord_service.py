import pytest
import time
from unittest.mock import patch, MagicMock
from bokusik.services.discord_rpc import DiscordRPCService, ActivityType

@pytest.fixture
def mock_presence():
    with patch('bokusik.services.discord_rpc.Presence') as mock:
        yield mock

def test_discord_rpc_service_connect(mock_presence):
    service = DiscordRPCService(client_id="12345")
    assert service.connect() is True
    mock_presence.return_value.connect.assert_called_once()
    assert service.connected is True

def test_discord_rpc_service_update_presence(mock_presence):
    service = DiscordRPCService(client_id="12345")
    service.connected = True
    service.rpc = mock_presence.return_value
    
    music_data = {
        "song": "Test Song", 
        "artist": "Test Artist", 
        "url": "http://test.com",
        "position_ms": 10000,
        "duration_ms": 200000
    }
    result = service.update_presence(music_data)
    
    assert result["status"] == "success"
    service.rpc.update.assert_called_once()
    kwargs = service.rpc.update.call_args[1]
    assert kwargs["details"] == "Test Song"
    assert "by Test Artist" in kwargs["state"]
    assert "start" in kwargs
    assert "end" in kwargs
    assert kwargs["end"] - kwargs["start"] == 200
    assert kwargs["activity_type"] == ActivityType.LISTENING
    assert "buttons" in kwargs
    assert kwargs["buttons"][0]["url"] == "http://test.com"
    assert kwargs["buttons"][0]["label"] == "Listen on YouTube"
    assert kwargs["large_image"] == "BokiCompanionIcon"
    assert "large_text" not in kwargs
    assert kwargs["small_image"] == "YouTube"
    assert kwargs["small_text"] == "YouTube"

def test_discord_rpc_service_update_presence_yt_music(mock_presence):
    service = DiscordRPCService(client_id="12345")
    service.connected = True
    service.rpc = mock_presence.return_value
    
    music_data = {
        "song": "Music Song", 
        "artist": "Music Artist", 
        "url": "https://music.youtube.com/watch?v=123",
    }
    service.update_presence(music_data)
    
    kwargs = service.rpc.update.call_args[1]
    assert kwargs["large_image"] == "BokiCompanionIcon"
    assert "large_text" not in kwargs
    assert kwargs["small_text"] == "YouTube Music"
    assert kwargs["small_image"] == "YouTubeMusic"
    assert kwargs["buttons"][0]["label"] == "Listen on YouTube Music"

def test_discord_rpc_service_paused(mock_presence):
    service = DiscordRPCService(client_id="12345")
    service.connected = True
    service.rpc = mock_presence.return_value
    
    music_data = {"song": "Test Song", "paused": True}
    result = service.update_presence(music_data)
    
    assert result["status"] == "success"
    service.rpc.clear.assert_called_once()
    assert service.last_song is None

def test_discord_rpc_service_loop_detection(mock_presence):
    service = DiscordRPCService(client_id="12345")
    service.connected = True
    service.rpc = mock_presence.return_value
    
    # First update
    with patch('time.time', return_value=1000000):
        service.update_presence({
            "song": "Loop Song", 
            "position_ms": 50000, 
            "duration_ms": 100000
        })
    first_start = service.start_timestamp
    assert first_start == 1000000 - 50
    
    # Update with jump back
    with patch('time.time', return_value=1000005):
        service.update_presence({
            "song": "Loop Song", 
            "position_ms": 10000, 
            "duration_ms": 100000
        })
    second_start = service.start_timestamp
    
    assert second_start != first_start
    assert second_start == 1000005 - 10

def test_discord_rpc_service_no_url_no_button(mock_presence):
    service = DiscordRPCService(client_id="12345")
    service.connected = True
    service.rpc = mock_presence.return_value
    
    music_data = {"song": "No URL", "url": None}
    service.update_presence(music_data)
    
    kwargs = service.rpc.update.call_args[1]
    assert "buttons" not in kwargs

def test_discord_rpc_service_fail_gracefully(mock_presence):
    mock_presence.return_value.connect.side_effect = Exception("Discord not running")
    service = DiscordRPCService(client_id="12345")
    
    result = service.update_presence({"song": "Test"})
    assert result["status"] == "error"
    assert service.connected is False

