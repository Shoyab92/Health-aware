"""HealthAware — application entry point.

The real implementation lives in the `backend/` package.
This file just exposes the WSGI app and runs the dev server.
"""
from backend import create_app


app = create_app()


if __name__ == "__main__":
    settings = app.config["SETTINGS"]
    app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
