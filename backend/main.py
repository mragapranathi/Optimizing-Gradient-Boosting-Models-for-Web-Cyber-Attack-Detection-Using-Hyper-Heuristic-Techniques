"""
Compatibility wrapper exposing the modular FastAPI app from app.main.
Allows starting via either `uvicorn app.main:app` or `uvicorn main:app`.
"""

from app.main import app

__all__ = ["app"]
