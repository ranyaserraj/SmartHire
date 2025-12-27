"""
Modèle pour l'historique des entretiens de simulation
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from ..database import Base


class InterviewHistory(Base):
    """Historique des résultats d'entretiens de simulation"""
    __tablename__ = "interview_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    cv_id = Column(Integer, ForeignKey("cvs.id", ondelete="SET NULL"), nullable=True, index=True)
    job_offer_id = Column(Integer, ForeignKey("scraped_offers.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Informations sur l'offre (au cas où elle serait supprimée)
    job_title = Column(String(255), nullable=True)
    company_name = Column(String(255), nullable=True)
    
    # Session d'entretien
    session_id = Column(String(100), nullable=False, index=True)
    
    # Résultats globaux
    score_global = Column(Float, nullable=False)  # Score global de 0 à 100
    total_questions = Column(Integer, nullable=False)
    questions_answered = Column(Integer, nullable=False)
    
    # Évaluation détaillée
    points_forts = Column(JSONB, nullable=True)  # Liste des points forts
    axes_amelioration = Column(JSONB, nullable=True)  # Liste des axes d'amélioration
    competences_demontrees = Column(JSONB, nullable=True)  # Compétences démontrées
    
    # Détails des réponses (optionnel, pour analyse approfondie)
    questions_reponses = Column(JSONB, nullable=True)  # Liste des Q&R avec scores
    
    # Recommandations
    recommandations = Column(Text, nullable=True)
    
    # Métadonnées
    duree_entretien_minutes = Column(Float, nullable=True)  # Durée de l'entretien en minutes
    created_at = Column(DateTime, server_default=func.now(), index=True)
    
    # Relations
    user = relationship("User", backref="interview_history")
    cv = relationship("CV", backref="interview_history")
    offer = relationship("ScrapedOffer", backref="interview_history")
    answers = relationship("InterviewAnswer", back_populates="interview_history", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<InterviewHistory(id={self.id}, user_id={self.user_id}, score={self.score_global}, date={self.created_at})>"

