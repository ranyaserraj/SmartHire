"""
Schémas Pydantic pour l'historique des entretiens et matchings
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============================================================================
# INTERVIEW HISTORY
# ============================================================================

class InterviewHistoryCreate(BaseModel):
    """Schéma pour créer un historique d'entretien"""
    cv_id: Optional[int] = None
    job_offer_id: Optional[int] = None
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    session_id: str
    score_global: float
    total_questions: int
    questions_answered: int
    points_forts: Optional[List[str]] = None
    axes_amelioration: Optional[List[str]] = None
    competences_demontrees: Optional[List[str]] = None
    questions_reponses: Optional[List[Dict[str, Any]]] = None
    recommandations: Optional[str] = None
    duree_entretien_minutes: Optional[float] = None


class InterviewHistoryResponse(BaseModel):
    """Schéma pour la réponse d'un historique d'entretien"""
    id: int
    user_id: int
    cv_id: Optional[int]
    job_offer_id: Optional[int]
    job_title: Optional[str]
    company_name: Optional[str]
    session_id: str
    score_global: float
    total_questions: int
    questions_answered: int
    points_forts: Optional[List[str]]
    axes_amelioration: Optional[List[str]]
    competences_demontrees: Optional[List[str]]
    questions_reponses: Optional[List[Dict[str, Any]]]
    recommandations: Optional[str]
    duree_entretien_minutes: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


class InterviewHistorySummary(BaseModel):
    """Résumé d'un historique d'entretien (pour la liste)"""
    id: int
    job_title: Optional[str]
    company_name: Optional[str]
    score_global: float
    total_questions: int
    questions_answered: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# MATCHING HISTORY
# ============================================================================

class MatchingHistoryCreate(BaseModel):
    """Schéma pour créer un historique de matching"""
    cv_id: Optional[int] = None
    job_offer_id: Optional[int] = None
    cv_name: Optional[str] = None
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    score_global: float
    probabilite_acceptation: Optional[float] = None
    score_competences: Optional[float] = None
    score_experience: Optional[float] = None
    score_localisation: Optional[float] = None
    score_formation: Optional[float] = None
    score_langues: Optional[float] = None
    competences_matchees: Optional[List[str]] = None
    competences_manquantes: Optional[List[str]] = None
    competences_bonus: Optional[List[str]] = None
    recommandations: Optional[List[str]] = None
    matching_type: Optional[str] = "cv_to_offer"


class MatchingHistoryResponse(BaseModel):
    """Schéma pour la réponse d'un historique de matching"""
    id: int
    user_id: int
    cv_id: Optional[int]
    job_offer_id: Optional[int]
    cv_name: Optional[str]
    job_title: Optional[str]
    company_name: Optional[str]
    score_global: float
    probabilite_acceptation: Optional[float]
    score_competences: Optional[float]
    score_experience: Optional[float]
    score_localisation: Optional[float]
    score_formation: Optional[float]
    score_langues: Optional[float]
    competences_matchees: Optional[List[str]]
    competences_manquantes: Optional[List[str]]
    competences_bonus: Optional[List[str]]
    recommandations: Optional[List[str]]
    matching_type: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class MatchingHistorySummary(BaseModel):
    """Résumé d'un historique de matching (pour la liste)"""
    id: int
    cv_name: Optional[str]
    job_title: Optional[str]
    company_name: Optional[str]
    score_global: float
    probabilite_acceptation: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# STATISTICS
# ============================================================================

class HistoryStatistics(BaseModel):
    """Statistiques globales de l'historique"""
    total_interviews: int
    average_interview_score: float
    total_matchings: int
    average_matching_score: float
    best_interview_score: Optional[float]
    best_matching_score: Optional[float]
    recent_activity_count: int  # Activité des 7 derniers jours

