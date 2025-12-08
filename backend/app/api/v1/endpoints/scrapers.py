"""
Endpoints pour le scraping d'offres d'emploi
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database import get_db
from app.scrapers.scraper_manager import ScraperManager
from app.core.deps import get_current_user
from app.models.user import User
from app.services.background_scraper import background_scraper_service

router = APIRouter()
scraper_manager = ScraperManager()


class ScrapeRequest(BaseModel):
    """Modèle de requête pour le scraping"""
    source: Optional[str] = None  # None = toutes les sources
    sources: Optional[List[str]] = None  # Liste de sources spécifiques
    query: str = "développeur"  # Terme de recherche (pour Indeed)
    location: str = "Maroc"  # Localisation (pour Indeed)
    max_offers: int = 50  # Nombre maximum d'offres par source


class ScrapeResponse(BaseModel):
    """Modèle de réponse pour le scraping"""
    success: bool
    message: str
    sources: Optional[dict] = None
    total_offers_scraped: Optional[int] = None
    total_offers_saved: Optional[int] = None


@router.get("/sources", response_model=List[str])
def list_scraping_sources():
    """
    Liste toutes les sources de scraping disponibles
    
    Returns:
        Liste des noms de sources (ex: ["indeed", "rekrute"])
    """
    return scraper_manager.list_sources()


@router.post("/run", response_model=ScrapeResponse)
def run_scraping(
    request: ScrapeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Lancer le scraping d'offres d'emploi
    
    Args:
        request: Paramètres de scraping
        db: Session de base de données
        current_user: Utilisateur authentifié
    
    Returns:
        Résultats du scraping
    """
    try:
        # Déterminer les sources à scraper
        sources_to_scrape = None
        if request.sources:
            sources_to_scrape = request.sources
        elif request.source:
            sources_to_scrape = [request.source]
        
        # Vérifier que les sources existent
        if sources_to_scrape:
            available_sources = scraper_manager.list_sources()
            invalid_sources = [s for s in sources_to_scrape if s not in available_sources]
            if invalid_sources:
                raise HTTPException(
                    status_code=400,
                    detail=f"Sources invalides: {', '.join(invalid_sources)}. Sources disponibles: {', '.join(available_sources)}"
                )
        
        # Lancer le scraping
        result = scraper_manager.scrape_all(
            db=db,
            sources=sources_to_scrape,
            query=request.query,
            location=request.location,
            max_offers_per_source=request.max_offers
        )
        
        if result["success"]:
            return ScrapeResponse(
                success=True,
                message=f"Scraping terminé: {result['total_offers_saved']} offres sauvegardées depuis {result['sources_count']} source(s)",
                sources=result["sources"],
                total_offers_scraped=result["total_offers_scraped"],
                total_offers_saved=result["total_offers_saved"]
            )
        else:
            return ScrapeResponse(
                success=False,
                message="Erreur lors du scraping",
                sources=result.get("sources", {})
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du scraping: {str(e)}"
        )


@router.post("/run/{source}", response_model=ScrapeResponse)
def run_scraping_source(
    source: str,
    query: str = Query("développeur", description="Terme de recherche"),
    location: str = Query("Maroc", description="Localisation"),
    max_offers: int = Query(50, description="Nombre maximum d'offres"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Lancer le scraping pour une source spécifique
    
    Args:
        source: Nom de la source (indeed, rekrute, etc.)
        query: Terme de recherche (pour Indeed)
        location: Localisation (pour Indeed)
        max_offers: Nombre maximum d'offres
        db: Session de base de données
        current_user: Utilisateur authentifié
    
    Returns:
        Résultats du scraping
    """
    try:
        result = scraper_manager.scrape_source(
            source=source,
            db=db,
            query=query,
            location=location,
            max_offers=max_offers
        )
        
        if result["success"]:
            return ScrapeResponse(
                success=True,
                message=f"Scraping de {source} terminé: {result['offers_saved']} offres sauvegardées",
                sources={source: result},
                total_offers_scraped=result["offers_scraped"],
                total_offers_saved=result["offers_saved"]
            )
        else:
            return ScrapeResponse(
                success=False,
                message=f"Erreur lors du scraping de {source}: {result.get('error', 'Erreur inconnue')}",
                sources={source: result}
            )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du scraping de {source}: {str(e)}"
        )


@router.get("/background/status")
def get_background_scraping_status():
    """
    Obtenir le statut du service de scraping en arrière-plan
    
    Returns:
        Statut du service (enabled, running, last_scraping_time, etc.)
    """
    return background_scraper_service.get_status()


@router.post("/background/trigger")
def trigger_background_scraping(
    current_user: User = Depends(get_current_user)
):
    """
    Déclencher un scraping manuel en arrière-plan
    
    Args:
        current_user: Utilisateur authentifié
    
    Returns:
        Confirmation que le scraping a été déclenché
    """
    result = background_scraper_service.trigger_manual_scraping()
    
    if result["success"]:
        return {
            "success": True,
            "message": result["message"]
        }
    else:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

