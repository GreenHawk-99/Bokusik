from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

def sanitize_url(url):
    """
    Sanitizes a URL by removing sensitive or unnecessary parameters.
    Specifically targets 'list' and 'index' parameters common in playlists.
    
    Args:
        url: The original URL string.
        
    Returns:
        A sanitized URL string.
    """
    if not url:
        return url
        
    try:
        parsed_url = urlparse(url)
        # Only process if there are query parameters
        if not parsed_url.query:
            return url
            
        params = parse_qs(parsed_url.query)
        
        # Parameters to remove
        params_to_remove = ['list', 'index', 'start_radio']
        
        # Filter parameters
        filtered_params = {k: v for k, v in params.items() if k.lower() not in params_to_remove}
        
        # Reconstruct the URL
        new_query = urlencode(filtered_params, doseq=True)
        sanitized_url = urlunparse((
            parsed_url.scheme,
            parsed_url.netloc,
            parsed_url.path,
            parsed_url.params,
            new_query,
            parsed_url.fragment
        ))
        
        return sanitized_url
    except Exception:
        # If parsing fails for any reason, return the original URL
        return url
