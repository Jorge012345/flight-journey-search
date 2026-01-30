"""FastAPI application entry point (project-level)."""

import uvicorn
from fastapi import FastAPI

from app.apis.v1.router import router

from app.settings.settings import SETTINGS

# Crear instancia de FastAPI (estilo project1)
app = FastAPI(
    title="Flight Journey Search",
    description="API to search journeys based on flight events",
    version="1.0.0",
)

# Incluir routers
app.include_router(router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Flight Journey Search API",
        "docs": "/docs",
        "health": "/health",
    }


def main() -> None:
    """Run the FastAPI application."""
    uvicorn.run(
        "main:app",
        host=SETTINGS.EVENTS.HOST,
        port=SETTINGS.EVENTS.PORT,
        reload=True,
    )


if __name__ == "__main__":
    main()

