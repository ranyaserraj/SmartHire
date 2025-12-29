from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from .offer import OfferResponse


class FavoriteCreate(BaseModel):
    """Schéma pour ajouter une offre aux favoris"""
    job_offer_id: int


class FavoriteResponse(BaseModel):
    """Schéma de réponse pour un favori"""
    id: int
    user_id: int
    job_offer_id: int
    created_at: datetime
    job_offer: Optional[OfferResponse] = None

    class Config:
        from_attributes = True


class FavoriteToggleResponse(BaseModel):
    """Schéma de réponse pour l'ajout/suppression d'un favori"""
    success: bool
    message: str
    is_favorite: bool

