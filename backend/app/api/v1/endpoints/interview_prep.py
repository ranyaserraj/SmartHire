import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_current_user
from app.models.cv import CV
from app.models.user import User
from app.schemas.interview import InterviewPrepRequest, InterviewPrepResponse
from app.services.interview_generator import InterviewGenerator

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/generate", response_model=InterviewPrepResponse)
async def generate_interview_prep(
    payload: InterviewPrepRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Génère des questions d'entretien personnalisées pour un CV donné.
    Note: La première génération peut prendre 1-2 minutes.
    """
    cv = (
        db.query(CV)
        .filter(CV.id == payload.cv_id, CV.user_id == current_user.id)
        .first()
    )
    if not cv:
        raise HTTPException(status_code=404, detail="CV introuvable")

    skills = cv.competences_extraites or []
    if not skills:
        raise HTTPException(
            status_code=400,
            detail="Aucune compétence trouvée dans ce CV. Veuillez extraire les compétences avant de générer des questions.",
        )

    cv_text = cv.contenu_texte or ""

    generator = InterviewGenerator()
    try:
        # Vérifier que Ollama est accessible avant de générer
        ai_service = generator.ai_service
        is_healthy, error_message = await ai_service.check_health()
        if not is_healthy or error_message:
            raise HTTPException(
                status_code=503,
                detail=error_message or (
                    "Ollama n'est pas accessible. "
                    "Veuillez démarrer Ollama avec: docker run -d -p 11434:11434 ollama/ollama"
                )
            )
        
        result = await generator.generate_interview(
            cv_text=cv_text,
            skills=skills,
            experience_level=payload.experience_level,
            num_questions=payload.num_questions,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Erreur lors de la génération des questions d'entretien")
        error_msg = str(e)
        if "Ollama" in error_msg or "connection" in error_msg.lower():
            raise HTTPException(
                status_code=503,
                detail=(
                    "Impossible de se connecter à Ollama. "
                    "Vérifiez que le service est démarré et accessible à http://localhost:11434"
                )
            )
        raise HTTPException(status_code=500, detail=error_msg)

    return result


