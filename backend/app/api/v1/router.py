from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    users,
    cvs,
    jobs,
    analysis,
    cover_letters,
    alerts,
    scrapers,
    interview_prep,
    interview_simulation,
    matching,
    history,
    favorites,
    admin,
)
from app.api.v1.endpoints import cover_letter_new

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(cvs.router, prefix="/cvs", tags=["cvs"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(cover_letters.router, prefix="/cover-letters", tags=["cover-letters"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(scrapers.router, prefix="/scrapers", tags=["scrapers"])
api_router.include_router(interview_prep.router, prefix="/interview-prep", tags=["interview-prep"])
api_router.include_router(interview_simulation.router, prefix="/interview-simulation", tags=["interview-simulation"])
api_router.include_router(matching.router, prefix="/matching", tags=["matching"])
api_router.include_router(history.router, prefix="/history", tags=["history"])
api_router.include_router(favorites.router, prefix="/favorites", tags=["favorites"])
api_router.include_router(cover_letter_new.router, prefix="/cover-letter", tags=["cover-letter"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])


