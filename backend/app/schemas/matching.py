"""
Schémas Pydantic pour le système de matching
"""
from typing import List, Dict, Optional
from pydantic import BaseModel, Field


class MatchingDetail(BaseModel):
    """Détail d'un critère de matching"""
    score: float = Field(..., ge=0, le=100, description="Score pour ce critère (0-100)")
    poids: float = Field(..., ge=0, le=100, description="Poids du critère en %")


class MatchingDetails(BaseModel):
    """Détails complets du matching"""
    competences: MatchingDetail
    experience: MatchingDetail
    localisation: MatchingDetail
    formation: MatchingDetail
    langues: MatchingDetail


class MatchingResult(BaseModel):
    """Résultat du matching entre un CV et une offre"""
    score_global: float = Field(..., ge=0, le=100, description="Score de matching global (0-100)")
    probabilite_acceptation: float = Field(..., ge=0, le=100, description="Probabilité d'acceptation (%)")
    details: MatchingDetails
    recommandations: List[str] = Field(default_factory=list, description="Recommandations pour améliorer le matching")


class MatchingRequest(BaseModel):
    """Requête de matching"""
    cv_id: int = Field(..., gt=0, description="ID du CV")
    offer_id: int = Field(..., gt=0, description="ID de l'offre")


class BulkMatchingRequest(BaseModel):
    """Requête de matching en masse"""
    cv_id: int = Field(..., gt=0, description="ID du CV")
    top_n: int = Field(default=10, ge=1, le=50, description="Nombre de meilleures offres à retourner")
    ville: Optional[str] = Field(None, description="Filtrer par ville")
    type_contrat: Optional[str] = Field(None, description="Filtrer par type de contrat")


class OfferWithMatch(BaseModel):
    """Offre avec son score de matching"""
    # Informations de l'offre
    id: int
    titre: str
    entreprise: Optional[str]
    ville: Optional[str]
    type_contrat: Optional[str]
    salaire: Optional[str]
    date_publication: Optional[str]
    url_source: str
    competences_requises: Optional[List[str]]
    
    # Scores de matching
    score_global: float
    probabilite_acceptation: float
    details: MatchingDetails
    recommandations: List[str]
    
    class Config:
        from_attributes = True


class BulkMatchingResponse(BaseModel):
    """Réponse au matching en masse"""
    cv_id: int
    total_offres_analysees: int
    meilleures_offres: List[OfferWithMatch]
    score_moyen: float = Field(..., description="Score moyen des offres matchées")
    temps_calcul_secondes: float = Field(..., description="Temps de calcul en secondes")

