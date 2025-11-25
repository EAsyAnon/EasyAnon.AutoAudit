"""
WSGI server entry point for the EAsyAnon AutoAudit Flask application.

This module uses Waitress, a production-ready WSGI server, to serve the Flask
application. It is the main entry point when the application runs in production
mode (packaged Electron app). The server runs on port 8000 by default and is
managed by the Electron main process.
"""

from waitress import serve
from app import app
import sys
import os
import signal

def signal_handler(signum, frame):
    """
    Handle shutdown signals (SIGTERM, SIGINT) for graceful server termination.

    Args:
        signum: Signal number received
        frame: Current stack frame
    """
    print("Received shutdown signal, stopping server...")
    sys.exit(0)

def main():
    """
    Initialize and start the Waitress WSGI server.

    This function:
    1. Registers signal handlers for graceful shutdown
    2. Configures host and port from environment variables or defaults
    3. Starts the Waitress server with the Flask app
    4. Handles errors and keyboard interrupts
    """
    # Register signal handlers for graceful shutdown when Electron closes or user terminates
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)

    # Get server configuration from environment variables with fallback defaults
    # Port 8000 is used in production (Electron app), port 5000 in development
    port = int(os.environ.get('PORT', 8000))
    host = os.environ.get('HOST', '127.0.0.1')  # Localhost only for security

    # Print startup messages that Electron can monitor to confirm server is ready
    print(f"Starting Flask server with Waitress on {host}:{port}")
    print("Server ready for Electron connection")
    sys.stdout.flush()  # Ensure output is immediately visible to Electron process

    try:
        # Start Waitress WSGI server with:
        # - app: Flask application instance
        # - host/port: Server binding configuration
        # - threads=4: Number of worker threads for handling concurrent requests
        # - _quiet=False: Enable logging output for debugging
        serve(app,
              host=host,
              port=port,
              threads=4,
              _quiet=False
              )
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        print("Server stopped by user")
        sys.exit(0)
    except Exception as e:
        # Log any startup errors and exit with error code
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()