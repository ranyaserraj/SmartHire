"""
Modèle pour l'historique des matchings CV-Offres
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from ..database import Base


class MatchingHistory(Base):
    """Historique des matchings entre CV et offres d'emploi"""
    __tablename__ = "matching_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    cv_id = Column(Integer, ForeignKey("cvs.id", ondelete="SET NULL"), nullable=True, index=True)
    job_offer_id = Column(Integer, ForeignKey("scraped_offers.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Informations sauvegardées (au cas où CV/offre seraient supprimés)
    cv_name = Column(String(255), nullable=True)
    job_title = Column(String(255), nullable=True)
    company_name = Column(String(255), nullable=True)
    
    # Scores de matching
    score_global = Column(Float, nullable=False)  # Score global de 0 à 100
    probabilite_acceptation = Column(Float, nullable=True)  # Probabilité d'acceptation
    
    # Détails des scores par critère
    score_competences = Column(Float, nullable=True)
    score_experience = Column(Float, nullable=True)
    score_localisation = Column(Float, nullable=True)
    score_formation = Column(Float, nullable=True)
    score_langues = Column(Float, nullable=True)
    
    # Compétences
    competences_matchees = Column(JSONB, nullable=True)  # Compétences en commun
    competences_manquantes = Column(JSONB, nullable=True)  # Compétences manquantes
    competences_bonus = Column(JSONB, nullable=True)  # Compétences supplémentaires du CV
    
    # Recommandations
    recommandations = Column(JSONB, nullable=True)  # Liste des recommandations
    
    # Type de matching
    matching_type = Column(String(50), nullable=True)  # "cv_to_offer" ou "offer_to_cv"
    
    # Métadonnées
    created_at = Column(DateTime, server_default=func.now(), index=True)
    
    # Relations
    user = relationship("User", backref="matching_history")
    cv = relationship("CV", backref="matching_history")
    offer = relationship("ScrapedOffer", backref="matching_history")
    
    def __repr__(self):
        return f"<MatchingHistory(id={self.id}, user_id={self.user_id}, score={self.score_global}, date={self.created_at})>"

