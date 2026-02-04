"""
Logic for processing and cleaning music metadata received from the extension.
"""

from bokusik.utils.validation import sanitize_url

def process_music_metadata(data):
    """
    Validates and cleans music data received from the browser extension.
    
    Args:
        data: A dictionary containing music info (song, artist, url, etc.)
        
    Returns:
        A cleaned dictionary with guaranteed keys.
        
    Raises:
        ValueError: If essential data (like song title) is missing.
    """
    if not data:
        raise ValueError("No data provided by the extension")

    song = data.get("song")
    artist = data.get("artist", "Unknown Artist")
    url = data.get("url")
    paused = data.get("paused", False)
    
    # Handle position_ms and duration_ms
    position_ms = data.get("position_ms")
    duration_ms = data.get("duration_ms")
    
    # Backward compatibility for 'timestamp'
    if position_ms is None and "timestamp" in data:
        ts = data["timestamp"]
        # If timestamp is small (e.g. < 10 hours in ms), treat it as position
        # 10 hours = 10 * 60 * 60 * 1000 = 36,000,000
        if isinstance(ts, (int, float)) and ts < 36000000:
            position_ms = int(ts)
        elif isinstance(ts, str) and ts.isdigit() and int(ts) < 36000000:
            position_ms = int(ts)

    # Validation and type casting
    try:
        if position_ms is not None:
            position_ms = max(0, int(position_ms))
        if duration_ms is not None:
            duration_ms = max(0, int(duration_ms))
            if duration_ms == 0:
                duration_ms = None
    except (ValueError, TypeError):
        position_ms = None
        duration_ms = None

    # The song title is the only strictly required piece of information
    if not song:
        raise ValueError("Song title is missing from the update")

    # Sanitize the URL if provided
    if url:
        url = sanitize_url(str(url))
        # Ensure only valid http(s) URLs are sent
        if not (url.startswith("http://") or url.startswith("https://")):
            url = None

    return {
        "song": str(song),
        "artist": str(artist),
        "url": url,
        "paused": bool(paused),
        "position_ms": position_ms,
        "duration_ms": duration_ms
    }
