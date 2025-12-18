"""
FastAPI Application Entry Point
AI-Native Textbook for Physical AI & Humanoid Robotics
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api import health, auth, chapters, progress, chat, translation, quiz
from src.config.database import close_db
from src.config.settings import settings, print_startup_info
from src.config.logging import logger
from src.middleware.error_handler import setup_exception_handlers
from src.middleware.rate_limit import RateLimitMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print_startup_info()
    logger.info("Application starting up")
    yield
    # Shutdown
    logger.info("Application shutting down")
    await close_db()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="Backend API for the Physical AI & Humanoid Robotics interactive textbook",
    version=settings.app_version,
    docs_url="/docs" if settings.debug else None,  # Disable docs in production
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

# Setup exception handlers
setup_exception_handlers(app)

# Add rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(auth.router)
app.include_router(chapters.router)
app.include_router(progress.router)
app.include_router(chat.router)
app.include_router(translation.router)
app.include_router(quiz.router)
