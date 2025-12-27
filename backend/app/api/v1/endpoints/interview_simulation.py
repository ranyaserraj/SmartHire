"""
Endpoints API pour la simulation d'entretien interactive
Utilise Web Speech API côté client (100% gratuit)
"""
import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.offer import Offer
from app.models.interview_history import InterviewHistory
from app.schemas.interview_simulation import (
    InterviewSessionStart,
    InterviewSessionResponse,
    AnswerSubmission,
    FinalEvaluation,
    SessionStatus,
)
from app.services.interview_evaluator import InterviewEvaluator
from app.services.local_ai_service import LocalAIService
from datetime import datetime

router = APIRouter()
logger = logging.getLogger(__name__)

# Service global
interview_evaluator = InterviewEvaluator()


@router.post("/start", response_model=InterviewSessionResponse)
async def start_interview_session(
    payload: InterviewSessionStart,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Démarre une nouvelle session d'entretien pour une offre d'emploi
    """
    logger.info(f"🎬 Démarrage session d'entretien pour offre #{payload.job_offer_id}")
    
    # Récupérer l'offre d'emploi
    offer = db.query(Offer).filter(Offer.id == payload.job_offer_id).first()
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Offre d'emploi #{payload.job_offer_id} introuvable"
        )
    
    # Extraire les compétences de l'offre
    skills = offer.competences_requises or []
    if not skills:
        # Fallback: essayer de parser la description
        skills = ["Communication", "Travail d'équipe", "Autonomie"]
        logger.warning(f"⚠️ Aucune compétence définie pour l'offre #{offer.id}, utilisation de compétences génériques")
    
    # Vérifier que Ollama est disponible
    ai_service = LocalAIService()
    is_healthy, error_message = await ai_service.check_health()
    if not is_healthy:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=error_message or "Service Ollama non disponible"
        )
    
    try:
        # Générer les questions d'entretien
        result = await interview_evaluator.generate_interview_for_job(
            job_title=offer.titre or "Poste",
            company=offer.entreprise or "Entreprise",
            job_description=offer.description or "",
            required_skills=skills,
            num_questions=payload.num_questions,
        )
        
        # Ajouter le job_offer_id à la session
        session_id = result["session_id"]
        session = interview_evaluator.get_session(session_id)
        if session:
            session.job_offer_id = payload.job_offer_id
        
        return InterviewSessionResponse(**result)
    
    except Exception as e:
        logger.exception("Erreur lors de la génération de l'entretien")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la génération: {str(e)}"
        )


@router.post("/submit-answer")
async def submit_answer(
    payload: AnswerSubmission,
    current_user: Any = Depends(get_current_user),
):
    """
    Soumet une réponse en texte (si pas d'audio ou en complément)
    """
    success = interview_evaluator.add_answer(
        session_id=payload.session_id,
        question_id=payload.question_id,
        answer_text=payload.answer_text,
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {payload.session_id} introuvable"
        )
    
    return {"status": "ok", "message": "Réponse enregistrée"}


@router.get("/session/{session_id}/status", response_model=SessionStatus)
async def get_session_status(
    session_id: str,
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère le statut d'une session d'entretien
    """
    session = interview_evaluator.get_session(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} introuvable"
        )
    
    return SessionStatus(
        session_id=session.session_id,
        job_title=session.job_title,
        current_question=len(session.answers) + 1,
        total_questions=len(session.questions),
        is_completed=session.is_completed(),
        started_at=session.started_at,
    )


@router.post("/evaluate/{session_id}", response_model=FinalEvaluation)
async def evaluate_interview(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Évalue l'entretien complet et retourne le score final
    """
    logger.info(f"📊 Évaluation finale de la session: {session_id}")
    
    try:
        result = await interview_evaluator.evaluate_interview(session_id)
        
        # Enregistrer dans l'historique
        session = interview_evaluator.get_session(session_id)
        if session:
            # Calculer la durée
            duree_minutes = None
            if session.started_at:
                duree_minutes = (datetime.now() - session.started_at).total_seconds() / 60
            
            # Récupérer job_offer_id et company_name (avec fallback pour anciennes sessions)
            job_offer_id = getattr(session, 'job_offer_id', None)
            company_name = getattr(session, 'company_name', None) or getattr(session, 'company', None)
            
            # Construire les questions_reponses avec la question et la réponse complètes
            questions_reponses = []
            for eval_item in result.get("answers_evaluation", []):
                q_id = eval_item["question_id"]
                # Trouver la question correspondante
                question_obj = next((q for q in session.questions if q["question_id"] == q_id), None)
                if question_obj:
                    questions_reponses.append({
                        "question": question_obj.get("question_text", ""),
                        "reponse": session.answers.get(q_id, ""),
                        "score": eval_item["score"],
                        "feedback": eval_item["feedback"],
                        "key_points_covered": eval_item.get("key_points_covered", []),
                        "improvements": eval_item.get("improvements", [])
                    })
            
            # Extraire les compétences démontrées des évaluations
            competences_demontrees = []
            for question in session.questions:
                skill = question.get("skill_assessed", "")
                if skill and skill not in competences_demontrees:
                    competences_demontrees.append(skill)
            
            history_entry = InterviewHistory(
                user_id=current_user.id,
                cv_id=None,  # TODO: Ajouter cv_id si disponible
                job_offer_id=job_offer_id,
                job_title=session.job_title,
                company_name=company_name,
                session_id=session_id,
                score_global=result["overall_score"],
                total_questions=len(session.questions),
                questions_answered=len(session.answers),
                points_forts=result.get("strengths", []),
                axes_amelioration=result.get("weaknesses", []),
                competences_demontrees=competences_demontrees,
                questions_reponses=questions_reponses,
                recommandations="\n".join(result.get("recommendations", [])),
                duree_entretien_minutes=duree_minutes,
            )
            
            db.add(history_entry)
            db.flush()  # Flush pour obtenir l'ID de history_entry
            
            # Sauvegarder chaque réponse du candidat dans la table interview_answers
            from app.models.interview_answer import InterviewAnswer
            import json
            
            for eval_item in result.get("answers_evaluation", []):
                q_id = eval_item["question_id"]
                question_obj = next((q for q in session.questions if q["question_id"] == q_id), None)
                
                if question_obj:
                    answer_entry = InterviewAnswer(
                        interview_history_id=history_entry.id,
                        question_id=q_id,
                        question_text=question_obj.get("question_text", ""),
                        skill_assessed=question_obj.get("skill_assessed", ""),
                        difficulty=question_obj.get("difficulty", ""),
                        answer_text=session.answers.get(q_id, ""),  # LA VRAIE RÉPONSE DU CANDIDAT
                        score=eval_item["score"],
                        feedback=eval_item["feedback"],
                        key_points_covered=json.dumps(eval_item.get("key_points_covered", []), ensure_ascii=False),
                        improvements=json.dumps(eval_item.get("improvements", []), ensure_ascii=False),
                    )
                    db.add(answer_entry)
            
            db.commit()
            logger.info(f"✅ Historique entretien enregistré (ID: {history_entry.id}) avec {len(session.answers)} réponses")
        
        return FinalEvaluation(**result)
    
    except ValueError as e:
        error_msg = str(e)
        logger.error(f"❌ Erreur d'évaluation: {error_msg}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    except Exception as e:
        logger.exception("Erreur lors de l'évaluation")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'évaluation: {str(e)}"
        )


@router.get("/health")
async def check_services_health():
    """
    Vérifie la santé des services (Ollama uniquement)
    La transcription utilise Web Speech API côté client (gratuit)
    """
    # Vérifier Ollama
    ai_service = LocalAIService()
    ollama_available, ollama_error = await ai_service.check_health()
    
    return {
        "speech_recognition": {
            "type": "Web Speech API",
            "location": "Client-side (navigateur)",
            "cost": "GRATUIT",
            "available": True,
        },
        "ollama": {
            "available": ollama_available,
            "error": ollama_error,
        },
        "ready": ollama_available,
    }

