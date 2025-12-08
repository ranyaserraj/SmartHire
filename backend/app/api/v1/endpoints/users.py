from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.user import User
from app.models.cv import CV
from app.models.analysis import Analysis
from app.core.deps import get_current_user
from app.schemas.user import UserResponse

router = APIRouter()

@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current authenticated user information"""
    user_dict = {
        "id": current_user.id,
        "nom": current_user.nom,
        "prenom": current_user.prenom,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "telephone": current_user.telephone,
        "photo_profil": current_user.photo_profil,
        "ville_preferee": current_user.ville_preferee,
        "salaire_minimum": current_user.salaire_minimum,
        "type_contrat_prefere": current_user.type_contrat_prefere,
        "secteur_activite": current_user.secteur_activite,
        "accepte_teletravail": current_user.accepte_teletravail or False,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at
    }
    return UserResponse(**user_dict)

@router.get("/stats")
def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Compter les CVs uploadés
    total_cvs = db.query(func.count(CV.id)).filter(CV.user_id == current_user.id).scalar()
    
    # Compter les analyses effectuées
    total_analyses = db.query(func.count(Analysis.id)).filter(Analysis.user_id == current_user.id).scalar()
    
    # Meilleur score
    best_score = db.query(func.max(Analysis.overall_score)).filter(Analysis.user_id == current_user.id).scalar()
    
    # Score moyen
    avg_score = db.query(func.avg(Analysis.overall_score)).filter(Analysis.user_id == current_user.id).scalar()
    
    return {
        "totalCVs": total_cvs or 0,
        "totalAnalyses": total_analyses or 0,
        "bestScore": round(best_score, 1) if best_score else 0,
        "avgScore": round(avg_score, 1) if avg_score else 0
    }


