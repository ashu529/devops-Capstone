"""Entry point to start the CampusFlow Flask server."""

import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5000"))
    app_env = os.environ.get("CAMPUSFLOW_ENV", "development").strip().lower()
    debug = (
        app_env != "production"
        and os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    )
    app.run(host=host, port=port, debug=debug)
