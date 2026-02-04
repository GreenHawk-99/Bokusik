import logging
import time
from urllib.parse import urlparse

from pypresence import Presence, ActivityType, StatusDisplayType

from bokusik.utils.config import Config

"""
Service for interacting with the Discord Rich Presence (RPC) API.
This handles connecting to the Discord desktop client and updating the user's status.
"""

logger = logging.getLogger(__name__)


class DiscordRPCService:
    """
    Manages the connection and status updates to Discord.
    """

    def __init__(self, client_id=None):
        # Uses the Client ID from configuration or an optional override
        self.client_id = client_id or Config.DISCORD_CLIENT_ID
        self.rpc = None
        self.connected = False

        # Track state to avoid redundant updates and handle loops
        self.last_song = None
        self.last_position_ms = None
        self.last_update_time = 0
        self.start_timestamp = None
        self.end_timestamp = None

    def connect(self):
        """
        Attempts to establish a connection with the Discord desktop app.
        
        Returns:
            True if the connection was successful, False otherwise.
        """
        # Check if a valid Client ID is configured
        if not self.client_id or self.client_id == "YOUR_DISCORD_APP_ID_HERE":
            logger.error("Discord Client ID not configured. Please check your .env file.")
            return False

        try:
            # Initialize pypresence with the Client ID
            self.rpc = Presence(self.client_id)
            self.rpc.connect()
            self.connected = True
            logger.info("Connected to Discord RPC")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Discord RPC: {e}")
            self.connected = False
            self.rpc = None
            return False

    def ensure_connected(self):
        """
        Checks if already connected, and if not, tries to connect.
        """
        if not self.connected or self.rpc is None:
            return self.connect()
        return True

    def update_presence(self, music_data):
        """
        Updates the Discord status with the provided music information.
        
        Args:
            music_data: Dict containing song, artist, url, and paused status.
            
        Returns:
            A status dictionary indicating success or failure.
        """
        if not self.ensure_connected():
            return {"status": "error", "message": "Discord not running or not configured"}

        try:
            song = music_data.get("song")
            artist = music_data.get("artist", "Unknown Artist")
            paused = music_data.get("paused", False)
            url = music_data.get("url")
            position_ms = music_data.get("position_ms")
            duration_ms = music_data.get("duration_ms")

            # If the music is paused, we clear the presence to avoid showing old info
            if paused:
                self.clear_presence()
                return {"status": "success", "message": "Presence cleared (paused)"}

            now = int(time.time())

            # Logic to decide if we need to reset the timer
            # Reset if:
            # 1. Different song
            # 2. Position jumped backwards significantly (> 2s)
            # 3. Position jumped forward significantly (more than expected time passed + 2s)

            should_reset_timer = False
            if song != self.last_song:
                should_reset_timer = True
            elif position_ms is not None and self.last_position_ms is not None:
                time_diff = now - self.last_update_time
                pos_diff = (position_ms - self.last_position_ms) / 1000.0

                # Jump backwards
                if pos_diff < -2:
                    should_reset_timer = True
                    logger.info(f"Loop detected for {song} (jumped back {abs(pos_diff):.1f}s)")
                # Jump forward (manual seek)
                elif pos_diff > time_diff + 2:
                    should_reset_timer = True
                    logger.info(f"Seek forward detected for {song} (jumped forward {pos_diff:.1f}s)")

            if should_reset_timer or self.start_timestamp is None:
                if position_ms is not None:
                    self.start_timestamp = now - int(position_ms / 1000)
                    if duration_ms:
                        self.end_timestamp = self.start_timestamp + int(duration_ms / 1000)
                    else:
                        self.end_timestamp = None
                else:
                    self.start_timestamp = now
                    self.end_timestamp = None

            # Update tracking state
            self.last_song = song
            self.last_position_ms = position_ms
            self.last_update_time = now

            # Determine if it's YouTube or YouTube Music
            is_music = url and "music.youtube.com" in url
            service_name = "YouTube Music" if is_music else "YouTube"
            service_asset = "youtube_music" if is_music else "youtube"

            # Prepare the data for Discord's Rich Presence
            # Note: Discord has a limit of 128 characters for these fields

            kwargs = {
                "activity_type": ActivityType.LISTENING,
                "status_display_type": StatusDisplayType.NAME,
                "name": service_name,
                "details": song[:128],
                "state": f"by {artist}"[:128],
                "large_image": "bokicompanion_text",
                "large_text": "Boki Companion",
                "small_image": service_asset,
                "small_text": service_name,  # Tooltip for a small image
                "start": self.start_timestamp,
                "end": self.end_timestamp,
            }

            if url and url.startswith(("http://", "https://")):
                # Keep label short (Discord has a tight limit)
                kwargs["buttons"] = [{"label": f"Open on {service_name}"[:32], "url": url}]

            # Send the update to Discord
            self.rpc.update(**kwargs)
            logger.info(f"Updated Discord Presence: {song} by {artist}")
            return {"status": "success", "message": f"Updated presence for {song}"}
        except Exception as e:
            logger.error(f"Error updating presence: {e}")
            self.connected = False  # Reset connection state on error
            return {"status": "error", "message": str(e)}

    def clear_presence(self):
        """
        Removes the "Now Playing" status from Discord and resets internal state.
        """
        # Reset internal tracking state
        self.last_song = None
        self.last_position_ms = None
        self.start_timestamp = None
        self.end_timestamp = None

        if self.connected and self.rpc:
            try:
                self.rpc.clear()
                logger.info("Cleared Discord Presence")
                return True
            except Exception as e:
                logger.error(f"Error clearing presence: {e}")
                self.connected = False
        return False


# Create a single shared instance of the service
discord_rpc_service = DiscordRPCService()


def update_discord_presence(music_data):
    """
    A simple wrapper function for the global discord_rpc_service.
    """
    return discord_rpc_service.update_presence(music_data)
