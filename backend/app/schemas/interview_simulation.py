"""
Schémas pour la simulation d'entretien interactive
"""
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class InterviewSessionStart(BaseModel):
    """Démarrer une session d'entretien pour une offre"""
    job_offer_id: int
    num_questions: int = Field(default=5, ge=3, le=10, description="Nombre de questions (3-10)")


class InterviewQuestion(BaseModel):
    """Question d'entretien"""
    question_id: int
    question_text: str
    skill_assessed: str
    difficulty: str


class InterviewSessionResponse(BaseModel):
    """Réponse au démarrage d'une session"""
    session_id: str
    job_title: str
    company: str
    questions: List[InterviewQuestion]
    total_questions: int


class AudioTranscriptionRequest(BaseModel):
    """Requête de transcription audio (fichier envoyé en multipart/form-data)"""
    session_id: str
    question_id: int


class AudioTranscriptionResponse(BaseModel):
    """Réponse de transcription"""
    transcription: str
    confidence: Optional[float] = None


class AnswerSubmission(BaseModel):
    """Soumission d'une réponse (texte transcrit)"""
    session_id: str
    question_id: int
    answer_text: str


class AnswerEvaluation(BaseModel):
    """Évaluation d'une réponse individuelle"""
    question_id: int
    score: float  # 0-100
    feedback: str
    key_points_covered: List[str]
    improvements: List[str]


class FinalEvaluation(BaseModel):
    """Évaluation finale de l'entretien"""
    session_id: str
    overall_score: float  # 0-100
    passed: bool
    grade: str  # A+, A, B, C, D, F
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    answers_evaluation: List[AnswerEvaluation]
    completed_at: datetime


class SessionStatus(BaseModel):
    """Statut d'une session d'entretien"""
    session_id: str
    job_title: str
    current_question: int
    total_questions: int
    is_completed: bool
    started_at: datetime

