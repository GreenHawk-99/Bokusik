import logging
from flask import Blueprint, request, jsonify
from bokusik.services.discord_rpc import discord_rpc_service
from bokusik.services.music_service import process_music_metadata

"""
Music-related routes for the Bokusik API.
Handles incoming data from the browser extension and triggers Discord updates.
"""

music_bp = Blueprint("music_bp", __name__)

@music_bp.route("/music", methods=["POST"])
def handle_music_data():
    """
    Endpoint to receive music data from the browser extension.
    
    Expected JSON payload:
    {
        "song": "Title",
        "artist": "Artist Name",
        "url": "https://youtube.com/...",
        "paused": false,
        "timestamp": 123456789
    }
    
    Returns:
        JSON response indicating success or failure.
    """
    try:
        # 1. Extract and validate data from the request
        music_data = process_music_metadata(request.json)
    except ValueError as e:
        # Return 400 Bad Request if data is missing or invalid
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": "Invalid request"}), 400

    # 2. Forward the music data to the Discord RPC service
    discord_result = discord_rpc_service.update_presence(music_data)
    
    # 3. Return the result of the Discord update to the extension
    if discord_result["status"] == "error":
        return jsonify(discord_result), 500
        
    return jsonify(discord_result), 200


