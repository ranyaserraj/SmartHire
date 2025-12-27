from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models.offer import Offer
from app.models.cv import CV
from app.schemas.job import OfferCreate, OfferResponse, OfferSearchParams
from app.core.deps import get_current_user
from app.services.matching_service import MatchingService

router = APIRouter()
matching_service = MatchingService()


@router.get("/recommended", response_model=List[dict])
def get_recommended_jobs(
    limit: int = Query(10, le=50),
    ville: Optional[str] = Query(None),
    type_contrat: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retourne les offres recommandées (les plus récentes et actives)
    """
    query = db.query(Offer).filter(Offer.est_active == True)
    
    # Filtres optionnels
    if ville:
        query = query.filter(Offer.ville.ilike(f"%{ville}%"))
    if type_contrat:
        query = query.filter(Offer.type_contrat.ilike(f"%{type_contrat}%"))
    
    # Trier par date de publication (les plus récentes en premier)
    query = query.order_by(desc(Offer.date_publication), desc(Offer.date_scraping))
    
    offers = query.limit(limit).all()
    
    # Formatter la réponse
    result = []
    for offer in offers:
        # Calcul de la date relative
        date_str = "N/A"
        if offer.date_publication:
            delta = datetime.now().date() - offer.date_publication
            if delta.days == 0:
                date_str = "Aujourd'hui"
            elif delta.days == 1:
                date_str = "Il y a 1 jour"
            elif delta.days < 7:
                date_str = f"Il y a {delta.days} jours"
            else:
                date_str = offer.date_publication.strftime("%d/%m/%Y")
        
        # Extraction des compétences
        competences = []
        if offer.competences_requises:
            if isinstance(offer.competences_requises, list):
                competences = offer.competences_requises[:5]  # Limiter à 5
            elif isinstance(offer.competences_requises, dict):
                competences = list(offer.competences_requises.keys())[:5]
        
        result.append({
            "id": offer.id,
            "titre": offer.titre,
            "entreprise": offer.entreprise or "Non spécifié",
            "ville": offer.ville or "Non spécifié",
            "scoreML": 85,  # TODO: Implémenter le vrai scoring basé sur le CV
            "probabilite": 75,  # TODO: Implémenter le calcul de probabilité
            "competences": competences,
            "salaire": offer.salaire or "Non spécifié",
            "type": offer.type_contrat or "Non spécifié",
            "datePublication": date_str,
            "url": offer.url_source,
            "description": offer.description[:200] + "..." if len(offer.description) > 200 else offer.description,
        })
    
    return result


@router.post("/", response_model=OfferResponse)
def create_job(job_data: OfferCreate, db: Session = Depends(get_db)):
    new_job = Offer(**job_data.dict())
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job


@router.get("/search", response_model=List[dict])
def search_jobs(
    poste: Optional[str] = Query(None),
    ville: Optional[str] = Query(None),
    type_contrat: Optional[str] = Query(None),
    salaire_min: Optional[int] = Query(None),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    """
    Recherche d'offres avec filtres
    """
    query = db.query(Offer).filter(Offer.est_active == True)
    
    if poste:
        query = query.filter(Offer.titre.ilike(f"%{poste}%"))
    if ville:
        query = query.filter(Offer.ville.ilike(f"%{ville}%"))
    if type_contrat:
        query = query.filter(Offer.type_contrat.ilike(f"%{type_contrat}%"))
    # Note: salaire_min nécessite parsing du champ salaire (ex: "15000-20000 MAD")
    
    query = query.order_by(desc(Offer.date_publication), desc(Offer.date_scraping))
    offers = query.limit(limit).all()
    
    # Formatter comme dans get_recommended_jobs
    result = []
    for offer in offers:
        date_str = "N/A"
        if offer.date_publication:
            delta = datetime.now().date() - offer.date_publication
            if delta.days == 0:
                date_str = "Aujourd'hui"
            elif delta.days == 1:
                date_str = "Il y a 1 jour"
            elif delta.days < 7:
                date_str = f"Il y a {delta.days} jours"
            else:
                date_str = offer.date_publication.strftime("%d/%m/%Y")
        
        competences = []
        if offer.competences_requises:
            if isinstance(offer.competences_requises, list):
                competences = offer.competences_requises[:5]
            elif isinstance(offer.competences_requises, dict):
                competences = list(offer.competences_requises.keys())[:5]
        
        result.append({
            "id": offer.id,
            "titre": offer.titre,
            "entreprise": offer.entreprise or "Non spécifié",
            "ville": offer.ville or "Non spécifié",
            "scoreML": 85,
            "probabilite": 75,
            "competences": competences,
            "salaire": offer.salaire or "Non spécifié",
            "type": offer.type_contrat or "Non spécifié",
            "datePublication": date_str,
            "url": offer.url_source,
            "description": offer.description[:200] + "..." if len(offer.description) > 200 else offer.description,
        })
    
    return result


@router.get("/{job_id}", response_model=dict)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """
    Récupère une offre spécifique par ID
    """
    offer = db.query(Offer).filter(Offer.id == job_id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    date_str = "N/A"
    if offer.date_publication:
        delta = datetime.now().date() - offer.date_publication
        if delta.days == 0:
            date_str = "Aujourd'hui"
        elif delta.days == 1:
            date_str = "Il y a 1 jour"
        elif delta.days < 7:
            date_str = f"Il y a {delta.days} jours"
        else:
            date_str = offer.date_publication.strftime("%d/%m/%Y")
    
    competences = []
    if offer.competences_requises:
        if isinstance(offer.competences_requises, list):
            competences = offer.competences_requises
        elif isinstance(offer.competences_requises, dict):
            competences = list(offer.competences_requises.keys())
    
    return {
        "id": offer.id,
        "titre": offer.titre,
        "entreprise": offer.entreprise or "Non spécifié",
        "ville": offer.ville or "Non spécifié",
        "localisation": offer.localisation or "",
        "scoreML": 85,
        "probabilite": 75,
        "competences": competences,
        "salaire": offer.salaire or "Non spécifié",
        "type": offer.type_contrat or "Non spécifié",
        "datePublication": date_str,
        "url": offer.url_source,
        "description": offer.description,
        "source": offer.source_site,
    }


@router.get("/", response_model=List[dict])
def get_all_jobs(
    skip: int = Query(0),
    limit: int = Query(10, le=100),
    db: Session = Depends(get_db)
):
    """
    Liste toutes les offres actives
    """
    offers = db.query(Offer).filter(Offer.est_active == True).order_by(
        desc(Offer.date_publication), desc(Offer.date_scraping)
    ).offset(skip).limit(limit).all()
    
    result = []
    for offer in offers:
        date_str = "N/A"
        if offer.date_publication:
            delta = datetime.now().date() - offer.date_publication
            if delta.days == 0:
                date_str = "Aujourd'hui"
            elif delta.days == 1:
                date_str = "Il y a 1 jour"
            elif delta.days < 7:
                date_str = f"Il y a {delta.days} jours"
            else:
                date_str = offer.date_publication.strftime("%d/%m/%Y")
        
        competences = []
        if offer.competences_requises:
            if isinstance(offer.competences_requises, list):
                competences = offer.competences_requises[:5]
            elif isinstance(offer.competences_requises, dict):
                competences = list(offer.competences_requises.keys())[:5]
        
        result.append({
            "id": offer.id,
            "titre": offer.titre,
            "entreprise": offer.entreprise or "Non spécifié",
            "ville": offer.ville or "Non spécifié",
            "scoreML": 85,
            "probabilite": 75,
            "competences": competences,
            "salaire": offer.salaire or "Non spécifié",
            "type": offer.type_contrat or "Non spécifié",
            "datePublication": date_str,
            "url": offer.url_source,
            "description": offer.description[:200] + "..." if len(offer.description) > 200 else offer.description,
        })
    
    return result


