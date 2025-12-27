"""
Modèle pour stocker les réponses des candidats aux entretiens
"""
from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class InterviewAnswer(Base):
    """Table pour stocker chaque réponse d'entretien"""
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relations
    interview_history_id = Column(Integer, ForeignKey("interview_history.id", ondelete="CASCADE"), nullable=False)
    
    # Données de la question
    question_id = Column(Integer, nullable=False)  # ID de la question dans la session
    question_text = Column(Text, nullable=False)  # Texte de la question posée
    skill_assessed = Column(String(200))  # Compétence évaluée
    difficulty = Column(String(50))  # junior/intermediaire/senior
    
    # Réponse du candidat
    answer_text = Column(Text, nullable=False)  # VRAIE réponse du candidat
    
    # Évaluation de la réponse
    score = Column(Float, nullable=False)  # Score de 0 à 100
    feedback = Column(Text)  # Feedback de l'IA
    key_points_covered = Column(Text)  # Points clés couverts (JSON string)
    improvements = Column(Text)  # Améliorations suggérées (JSON string)
    
    # Timestamps
    answered_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    interview_history = relationship("InterviewHistory", back_populates="answers")

