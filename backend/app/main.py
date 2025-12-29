from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .database import engine, Base
from .config import settings, create_upload_dirs
from .api.v1.router import api_router
from .init_admin import initialize_admin_system

# Create FastAPI app
app = FastAPI(
    title="SmartHire API",
    description="API pour l'analyse de CV et le matching d'offres d'emploi",
    version="1.0.0"
)

# Configure CORS - IMPORTANT: Must be added before other middleware
# More permissive headers list to ensure all requests work
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # Use specific origins to allow credentials
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
    expose_headers=["*"],
    max_age=3600,
)

# Create database tables
print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("✓ Database tables created")

# Initialize admin system (add columns and create default admin)
try:
    initialize_admin_system()
except Exception as e:
    print(f"Warning: Could not initialize admin system: {e}")
    import traceback
    traceback.print_exc()

# Create upload directories
print("Creating upload directories...")
create_upload_dirs()

# Mount static files
try:
    app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")
    print(f"✓ Static files mounted at /uploads")
except Exception as e:
    print(f"Warning: Could not mount static files: {e}")

# Include API v1 router
app.include_router(api_router, prefix="/api/v1")

# Root endpoint
@app.get("/")
def root():
    return {"message": "SmartHire API v1.0"}

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Startup event
@app.on_event("startup")
async def startup_event():
    print("\n" + "="*50)
    print("🚀 SmartHire API Started")
    print("="*50)
    print(f"📚 Documentation: http://localhost:8000/docs")
    print(f"🔍 Alternative docs: http://localhost:8000/redoc")
    print(f"💾 Database: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'configured'}")
    print(f"🌐 CORS Origins: {', '.join(settings.CORS_ORIGINS)}")
    print("="*50 + "\n")
    
    # Démarrer le service de scraping en arrière-plan
    try:
        from app.services.background_scraper import background_scraper_service
        background_scraper_service.start()
        print("✅ Service de scraping en arrière-plan initialisé")
    except Exception as e:
        print(f"⚠️ Erreur lors du démarrage du service de scraping: {e}")
        import traceback
        traceback.print_exc()

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Arrêter le service de scraping à l'arrêt de l'application"""
    try:
        from app.services.background_scraper import background_scraper_service
        background_scraper_service.stop()
        print("🛑 Service de scraping arrêté")
    except Exception as e:
        print(f"⚠️ Erreur lors de l'arrêt du service de scraping: {e}")
