"""Serve the built single-page app from the API process (one-container deployments)."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse


def serve_frontend(app: FastAPI, static_dir: Path) -> None:
    """Add a catch-all GET route. Register it last so that real API routes win."""
    root = static_dir.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(404)
        file = (root / path).resolve()
        if file.is_relative_to(root) and file.is_file():
            return FileResponse(file)
        # A missing asset must not be answered with HTML; any other path is an app route.
        if path.startswith("assets/"):
            raise HTTPException(404)
        return FileResponse(root / "index.html")
