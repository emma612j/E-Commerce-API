"""
E-Commerce REST API - Entry Point

This script initializes the database and starts the FastAPI server.

Usage:
    python main.py          # Run with auto-reload
    
Or use uvicorn directly:
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
