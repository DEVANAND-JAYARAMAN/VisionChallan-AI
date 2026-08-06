import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import APP_NAME, VERSION, ALLOWED_ORIGINS
from app.models.helmet_detector import load_model
from app.api.routes.detection import router as detection_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load the model when the application starts
logger.info("Starting application initialization...")
model = load_model()

# Create FastAPI application
app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="VisionChallan AI - Helmet Detection API",
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(detection_router)

@app.get("/")
async def root():
    return {"message": f"Welcome to {APP_NAME}", "version": VERSION}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)