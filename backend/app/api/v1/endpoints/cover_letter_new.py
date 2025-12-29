"""
Nouveaux endpoints pour la génération de lettres de motivation
Liés directement aux offres d'emploi et CVs
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Optional
from pydantic import BaseModel

from ....database import get_db
from ....core.deps import get_current_user
from ....models.user import User
from ....models.cv import CV
from ....models.offer import ScrapedOffer
from ....services.cover_letter_generator import CoverLetterGenerator


router = APIRouter()


class GenerateCoverLetterRequest(BaseModel):
    """Requête pour générer une lettre de motivation"""
    job_offer_id: int
    cv_id: Optional[int] = None  # Si None, utilise le dernier CV


class CoverLetterVersionsResponse(BaseModel):
    """Réponse avec les 3 versions de la lettre"""
    formal_version: str
    dynamic_version: str
    creative_version: str
    email_template: Dict[str, str]
    interview_questions: list
    offer_title: str
    offer_company: str


@router.post("/generate", response_model=CoverLetterVersionsResponse)
async def generate_cover_letter_for_offer(
    request: GenerateCoverLetterRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Génère une lettre de motivation adaptée à une offre d'emploi
    
    - Récupère l'offre et le CV
    - Génère 3 versions (formelle, dynamique, créative)
    - Génère un template d'email
    - Génère des questions d'entretien probables
    """
    
    # Récupérer l'offre
    offer = db.query(ScrapedOffer).filter(
        ScrapedOffer.id == request.job_offer_id
    ).first()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offre d'emploi non trouvée"
        )
    
    # Récupérer le CV (le dernier ou celui spécifié)
    if request.cv_id:
        cv = db.query(CV).filter(
            CV.id == request.cv_id,
            CV.user_id == current_user.id
        ).first()
    else:
        cv = db.query(CV).filter(
            CV.user_id == current_user.id
        ).order_by(CV.created_at.desc()).first()
    
    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun CV trouvé"
        )
    
    # Préparer les données
    user_data = {
        "prenom": current_user.prenom or "",
        "nom": current_user.nom or "",
        "email": current_user.email or "",
        "telephone": current_user.telephone or "",
        "ville": current_user.ville_preferee or ""
    }
    
    cv_data = {
        "competences_extraites": cv.competences_extraites or [],
        "contenu_texte": cv.contenu_texte or ""
    }
    
    offer_data = {
        "titre": offer.titre,
        "entreprise": offer.entreprise,
        "ville": offer.ville,
        "description": offer.description,
        "type_contrat": offer.type_contrat,
        "salaire": offer.salaire
    }
    
    # Générer les lettres
    generator = CoverLetterGenerator()
    
    try:
        formal_version = generator.generate_cover_letter(
            cv_data, offer_data, user_data, style="formal"
        )
        
        dynamic_version = generator.generate_cover_letter(
            cv_data, offer_data, user_data, style="dynamic"
        )
        
        creative_version = generator.generate_cover_letter(
            cv_data, offer_data, user_data, style="creative"
        )
        
        email_template = generator.generate_email_template(offer_data, user_data)
        
        interview_questions = generator.generate_interview_prep(offer_data, cv_data)
        
        return CoverLetterVersionsResponse(
            formal_version=formal_version,
            dynamic_version=dynamic_version,
            creative_version=creative_version,
            email_template=email_template,
            interview_questions=interview_questions,
            offer_title=offer.titre,
            offer_company=offer.entreprise or "l'entreprise"
        )
        
    except Exception as e:
        print(f"Erreur génération lettre: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la génération: {str(e)}"
        )


@router.get("/health")
async def check_ollama_health():
    """Vérifie si Ollama est disponible"""
    generator = CoverLetterGenerator()
    try:
        import requests
        response = requests.get(f"{generator.ollama_url}/api/tags", timeout=5)
        if response.status_code == 200:
            return {"status": "ok", "ollama_available": True}
    except:
        pass
    
    return {"status": "fallback", "ollama_available": False, "message": "Ollama non disponible, utilisation du mode fallback"}

