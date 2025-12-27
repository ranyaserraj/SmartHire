"""
Endpoints API pour l'historique des entretiens et matchings
"""
import logging
from typing import Any, List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, func

from app.core.deps import get_current_user
from app.database import get_db
from app.models.interview_history import InterviewHistory
from app.models.matching_history import MatchingHistory
from app.schemas.history import (
    InterviewHistoryResponse,
    InterviewHistorySummary,
    MatchingHistoryResponse,
    MatchingHistorySummary,
    HistoryStatistics,
)

router = APIRouter()
logger = logging.getLogger(__name__)


# ============================================================================
# INTERVIEW HISTORY ENDPOINTS
# ============================================================================

@router.get("/interviews", response_model=List[InterviewHistorySummary])
async def get_interview_history(
    limit: int = Query(20, ge=1, le=100, description="Nombre de résultats"),
    skip: int = Query(0, ge=0, description="Nombre de résultats à sauter"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère l'historique des entretiens de l'utilisateur
    """
    logger.info(f"📚 Récupération historique entretiens pour user #{current_user.id}")
    
    interviews = (
        db.query(InterviewHistory)
        .filter(InterviewHistory.user_id == current_user.id)
        .order_by(desc(InterviewHistory.created_at))
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return interviews


@router.get("/interviews/{interview_id}", response_model=InterviewHistoryResponse)
async def get_interview_detail(
    interview_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère les détails d'un entretien spécifique
    """
    interview = (
        db.query(InterviewHistory)
        .filter(
            and_(
                InterviewHistory.id == interview_id,
                InterviewHistory.user_id == current_user.id
            )
        )
        .first()
    )
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Entretien introuvable"
        )
    
    return interview


@router.delete("/interviews/{interview_id}")
async def delete_interview_history(
    interview_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Supprime un entretien de l'historique
    """
    interview = (
        db.query(InterviewHistory)
        .filter(
            and_(
                InterviewHistory.id == interview_id,
                InterviewHistory.user_id == current_user.id
            )
        )
        .first()
    )
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Entretien introuvable"
        )
    
    db.delete(interview)
    db.commit()
    
    return {"message": "Entretien supprimé avec succès"}


# ============================================================================
# MATCHING HISTORY ENDPOINTS
# ============================================================================

@router.get("/matchings", response_model=List[MatchingHistorySummary])
async def get_matching_history(
    limit: int = Query(20, ge=1, le=100, description="Nombre de résultats"),
    skip: int = Query(0, ge=0, description="Nombre de résultats à sauter"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère l'historique des matchings de l'utilisateur
    """
    logger.info(f"📚 Récupération historique matchings pour user #{current_user.id}")
    
    matchings = (
        db.query(MatchingHistory)
        .filter(MatchingHistory.user_id == current_user.id)
        .order_by(desc(MatchingHistory.created_at))
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return matchings


@router.get("/matchings/{matching_id}", response_model=MatchingHistoryResponse)
async def get_matching_detail(
    matching_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère les détails d'un matching spécifique
    """
    matching = (
        db.query(MatchingHistory)
        .filter(
            and_(
                MatchingHistory.id == matching_id,
                MatchingHistory.user_id == current_user.id
            )
        )
        .first()
    )
    
    if not matching:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Matching introuvable"
        )
    
    return matching


@router.delete("/matchings/{matching_id}")
async def delete_matching_history(
    matching_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Supprime un matching de l'historique
    """
    matching = (
        db.query(MatchingHistory)
        .filter(
            and_(
                MatchingHistory.id == matching_id,
                MatchingHistory.user_id == current_user.id
            )
        )
        .first()
    )
    
    if not matching:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Matching introuvable"
        )
    
    db.delete(matching)
    db.commit()
    
    return {"message": "Matching supprimé avec succès"}


# ============================================================================
# STATISTICS ENDPOINT
# ============================================================================

@router.get("/statistics", response_model=HistoryStatistics)
async def get_history_statistics(
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère les statistiques globales de l'historique
    """
    logger.info(f"📊 Récupération statistiques pour user #{current_user.id}")
    
    # Statistiques entretiens
    interview_stats = db.query(
        func.count(InterviewHistory.id).label("total"),
        func.avg(InterviewHistory.score_global).label("avg_score"),
        func.max(InterviewHistory.score_global).label("max_score"),
    ).filter(InterviewHistory.user_id == current_user.id).first()
    
    # Statistiques matchings
    matching_stats = db.query(
        func.count(MatchingHistory.id).label("total"),
        func.avg(MatchingHistory.score_global).label("avg_score"),
        func.max(MatchingHistory.score_global).label("max_score"),
    ).filter(MatchingHistory.user_id == current_user.id).first()
    
    # Activité récente (7 derniers jours)
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_interviews = db.query(func.count(InterviewHistory.id)).filter(
        and_(
            InterviewHistory.user_id == current_user.id,
            InterviewHistory.created_at >= seven_days_ago
        )
    ).scalar()
    
    recent_matchings = db.query(func.count(MatchingHistory.id)).filter(
        and_(
            MatchingHistory.user_id == current_user.id,
            MatchingHistory.created_at >= seven_days_ago
        )
    ).scalar()
    
    return HistoryStatistics(
        total_interviews=interview_stats.total or 0,
        average_interview_score=round(interview_stats.avg_score or 0, 1),
        total_matchings=matching_stats.total or 0,
        average_matching_score=round(matching_stats.avg_score or 0, 1),
        best_interview_score=round(interview_stats.max_score or 0, 1) if interview_stats.max_score else None,
        best_matching_score=round(matching_stats.max_score or 0, 1) if matching_stats.max_score else None,
        recent_activity_count=(recent_interviews or 0) + (recent_matchings or 0),
    )

