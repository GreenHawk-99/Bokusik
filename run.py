from bokusik import create_app, __version__

"""
Main entry point for the Bokusik Companion App.
This script starts the local Flask server that listens for music updates 
from the browser extension and communicates with Discord.
"""

if __name__ == '__main__':
    # Create the Flask application instance
    app = create_app()
    
    print("---------------------------------------")
    print("Bokusik Companion App v"+__version__+" is running...")
    print("---------------------------------------")
    
    # Run the server on the local loopback address
    app.run(host="127.0.0.1", port=5000, debug=True)
