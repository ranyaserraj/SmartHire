from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ....database import get_db
from ....core.deps import get_current_user
from ....models.user import User
from ....models.favorite import Favorite
from ....models.offer import ScrapedOffer
from ....schemas.favorite import FavoriteCreate, FavoriteResponse, FavoriteToggleResponse

router = APIRouter()


@router.post("/toggle/{job_offer_id}", response_model=FavoriteToggleResponse)
async def toggle_favorite(
    job_offer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Ajouter ou retirer une offre des favoris (toggle)
    """
    # Vérifier que l'offre existe
    job_offer = db.query(ScrapedOffer).filter(ScrapedOffer.id == job_offer_id).first()
    if not job_offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offre d'emploi non trouvée"
        )
    
    # Vérifier si l'offre est déjà en favoris
    existing_favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.job_offer_id == job_offer_id
    ).first()
    
    if existing_favorite:
        # Retirer des favoris
        db.delete(existing_favorite)
        
        # Décrémenter le compteur de favoris
        if job_offer.favoris_count > 0:
            job_offer.favoris_count -= 1
        
        db.commit()
        return FavoriteToggleResponse(
            success=True,
            message="Offre retirée des favoris",
            is_favorite=False
        )
    else:
        # Ajouter aux favoris
        new_favorite = Favorite(
            user_id=current_user.id,
            job_offer_id=job_offer_id
        )
        db.add(new_favorite)
        
        # Incrémenter le compteur de favoris
        job_offer.favoris_count += 1
        
        db.commit()
        db.refresh(new_favorite)
        return FavoriteToggleResponse(
            success=True,
            message="Offre ajoutée aux favoris",
            is_favorite=True
        )


@router.get("/", response_model=List[FavoriteResponse])
async def get_favorites(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Récupérer toutes les offres favorites de l'utilisateur
    """
    favorites = db.query(Favorite).filter(
        Favorite.user_id == current_user.id
    ).order_by(Favorite.created_at.desc()).all()
    
    return favorites


@router.get("/check/{job_offer_id}", response_model=dict)
async def check_favorite(
    job_offer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Vérifier si une offre est dans les favoris
    """
    favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.job_offer_id == job_offer_id
    ).first()
    
    return {"is_favorite": favorite is not None}


@router.delete("/{job_offer_id}", response_model=dict)
async def remove_favorite(
    job_offer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retirer une offre des favoris
    """
    favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.job_offer_id == job_offer_id
    ).first()
    
    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offre non trouvée dans les favoris"
        )
    
    # Récupérer l'offre pour décrémenter le compteur
    job_offer = db.query(ScrapedOffer).filter(ScrapedOffer.id == job_offer_id).first()
    
    db.delete(favorite)
    
    # Décrémenter le compteur de favoris
    if job_offer and job_offer.favoris_count > 0:
        job_offer.favoris_count -= 1
    
    db.commit()
    
    return {"success": True, "message": "Offre retirée des favoris"}


@router.get("/count", response_model=dict)
async def get_favorites_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtenir le nombre d'offres favorites
    """
    count = db.query(Favorite).filter(
        Favorite.user_id == current_user.id
    ).count()
    
    return {"count": count}

