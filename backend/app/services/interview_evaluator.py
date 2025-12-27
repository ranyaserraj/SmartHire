"""
Service d'évaluation des entretiens d'embauche
Génère des questions et évalue les réponses
"""
import json
import logging
import uuid
from typing import Any, Dict, List, Optional
from datetime import datetime

from app.services.local_ai_service import LocalAIService

logger = logging.getLogger(__name__)


class InterviewSession:
    """Représente une session d'entretien en cours"""
    
    def __init__(
        self,
        session_id: str,
        job_title: str,
        company: str,
        questions: List[Dict[str, Any]],
    ):
        self.session_id = session_id
        self.job_title = job_title
        self.company = company
        self.questions = questions
        self.answers: Dict[int, str] = {}  # question_id -> answer_text
        self.started_at = datetime.now()
        self.completed_at: Optional[datetime] = None
    
    def add_answer(self, question_id: int, answer_text: str):
        """Ajoute une réponse à une question"""
        self.answers[question_id] = answer_text
    
    def is_completed(self) -> bool:
        """Vérifie si toutes les questions ont été répondues"""
        return len(self.answers) == len(self.questions)
    
    def get_question(self, question_id: int) -> Optional[Dict[str, Any]]:
        """Récupère une question par son ID"""
        for q in self.questions:
            if q["question_id"] == question_id:
                return q
        return None


class InterviewEvaluator:
    """Service pour générer et évaluer des entretiens"""
    
    def __init__(self, ai_service: Optional[LocalAIService] = None):
        self.ai_service = ai_service or LocalAIService()
        # Stockage en mémoire des sessions (pour production, utiliser Redis ou DB)
        self.sessions: Dict[str, InterviewSession] = {}
    
    async def generate_interview_for_job(
        self,
        job_title: str,
        company: str,
        job_description: str,
        required_skills: List[str],
        num_questions: int = 5,
    ) -> Dict[str, Any]:
        """
        Génère des questions d'entretien pour une offre d'emploi
        
        Args:
            job_title: Titre du poste
            company: Nom de l'entreprise
            job_description: Description du poste
            required_skills: Compétences requises
            num_questions: Nombre de questions à générer
        
        Returns:
            Dict avec session_id et liste de questions
        """
        logger.info(f"🎯 Génération d'entretien pour: {job_title} @ {company}")
        
        # Construire le prompt
        prompt = self._build_interview_prompt(
            job_title, company, job_description, required_skills, num_questions
        )
        
        # Générer les questions avec l'IA
        result = await self.ai_service.generate_json(prompt)
        
        if not isinstance(result, dict) or "questions" not in result:
            raise RuntimeError("Format de réponse IA invalide pour la génération d'entretien")
        
        questions = result["questions"]
        
        # S'assurer qu'on a le bon nombre de questions
        if len(questions) < num_questions:
            logger.warning(f"⚠️ Seulement {len(questions)} questions générées sur {num_questions} demandées")
        elif len(questions) > num_questions:
            questions = questions[:num_questions]
        
        # Ajouter des IDs aux questions
        for i, q in enumerate(questions):
            q["question_id"] = i + 1
        
        # Créer une session
        session_id = str(uuid.uuid4())
        session = InterviewSession(
            session_id=session_id,
            job_title=job_title,
            company=company,
            questions=questions,
        )
        self.sessions[session_id] = session
        
        logger.info(f"✅ Session créée: {session_id} avec {len(questions)} questions")
        
        return {
            "session_id": session_id,
            "job_title": job_title,
            "company": company,
            "questions": questions,
            "total_questions": len(questions),
        }
    
    def _build_interview_prompt(
        self,
        job_title: str,
        company: str,
        job_description: str,
        required_skills: List[str],
        num_questions: int,
    ) -> str:
        """Construit le prompt pour générer les questions d'entretien"""
        skills_str = ", ".join(required_skills[:10])  # Limiter à 10 compétences
        
        template = {
            "questions": [
                {
                    "question_text": "",
                    "skill_assessed": "",
                    "difficulty": "",
                    "expected_keywords": [],
                }
            ]
        }
        
        prompt = f"""
Tu es un recruteur technique pour {company}. Tu dois créer {num_questions} questions d'entretien pour le poste de "{job_title}".

Contexte du poste:
- Description: {job_description[:500]}
- Compétences requises: {skills_str}

Instructions:
1) Génère EXACTEMENT {num_questions} questions d'entretien pertinentes
2) Questions variées: techniques, situationnelles, expérience
3) Pour chaque question, indique:
   - question_text: La question à poser
   - skill_assessed: La compétence évaluée
   - difficulty: junior/intermediaire/senior
   - expected_keywords: 5-8 mots-clés attendus dans une bonne réponse
4) Réponds STRICTEMENT en JSON valide:

{json.dumps(template, indent=2, ensure_ascii=False)}

Contraintes:
- Le JSON DOIT être valide
- Exactement {num_questions} questions
- Questions claires et professionnelles
- Mots-clés concrets et vérifiables
"""
        return prompt
    
    def get_session(self, session_id: str) -> Optional[InterviewSession]:
        """Récupère une session d'entretien"""
        return self.sessions.get(session_id)
    
    def add_answer(self, session_id: str, question_id: int, answer_text: str) -> bool:
        """
        Ajoute une réponse à une session
        
        Returns:
            True si succès, False si session introuvable
        """
        session = self.get_session(session_id)
        if not session:
            return False
        
        session.add_answer(question_id, answer_text)
        logger.info(f"✅ Réponse ajoutée: session={session_id}, question={question_id}")
        return True
    
    async def evaluate_interview(self, session_id: str) -> Dict[str, Any]:
        """
        Évalue toutes les réponses d'une session et génère un score final
        
        Args:
            session_id: ID de la session
        
        Returns:
            Évaluation complète avec score et feedback
        """
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session introuvable: {session_id}")
        
        if not session.is_completed():
            raise ValueError(
                f"Entretien incomplet: {len(session.answers)}/{len(session.questions)} réponses"
            )
        
        logger.info(f"📊 Évaluation de la session: {session_id}")
        
        # Évaluer chaque réponse
        answers_evaluation = []
        total_score = 0.0
        
        for question in session.questions:
            q_id = question["question_id"]
            answer = session.answers.get(q_id, "")
            
            evaluation = await self._evaluate_single_answer(
                question=question,
                answer=answer,
                job_title=session.job_title,
            )
            
            answers_evaluation.append(evaluation)
            total_score += evaluation["score"]
        
        # Calculer le score moyen
        overall_score = total_score / len(session.questions)
        
        # Déterminer si le candidat a réussi (seuil: 60%)
        passed = overall_score >= 60.0
        
        # Attribuer une note
        grade = self._calculate_grade(overall_score)
        
        # Générer un résumé global avec l'IA
        summary = await self._generate_global_feedback(
            session=session,
            answers_evaluation=answers_evaluation,
            overall_score=overall_score,
        )
        
        session.completed_at = datetime.now()
        
        result = {
            "session_id": session_id,
            "overall_score": round(overall_score, 1),
            "passed": passed,
            "grade": grade,
            "strengths": summary.get("strengths", []),
            "weaknesses": summary.get("weaknesses", []),
            "recommendations": summary.get("recommendations", []),
            "answers_evaluation": answers_evaluation,
            "completed_at": session.completed_at.isoformat(),
        }
        
        logger.info(f"✅ Évaluation terminée: score={overall_score:.1f}, grade={grade}, passed={passed}")
        return result
    
    async def _evaluate_single_answer(
        self,
        question: Dict[str, Any],
        answer: str,
        job_title: str,
    ) -> Dict[str, Any]:
        """Évalue une réponse individuelle"""
        
        expected_keywords = question.get("expected_keywords", [])
        skill_assessed = question.get("skill_assessed", "")
        
        prompt = f"""
Tu es un évaluateur d'entretien pour le poste: {job_title}

Question posée: {question["question_text"]}
Compétence évaluée: {skill_assessed}
Mots-clés attendus: {", ".join(expected_keywords)}

Réponse du candidat:
"{answer}"

Évalue cette réponse et réponds en JSON strictement:
{{
  "score": 75,
  "feedback": "Bonne compréhension de...",
  "key_points_covered": ["point1", "point2"],
  "improvements": ["amélioration1", "amélioration2"]
}}

Critères:
- score: 0-100 (pertinence, clarté, mots-clés couverts)
- feedback: 1-2 phrases constructives
- key_points_covered: points positifs (2-3)
- improvements: axes d'amélioration (1-2)
"""
        
        try:
            result = await self.ai_service.generate_json(prompt)
            
            return {
                "question_id": question["question_id"],
                "score": float(result.get("score", 50)),
                "feedback": result.get("feedback", "Réponse reçue."),
                "key_points_covered": result.get("key_points_covered", []),
                "improvements": result.get("improvements", []),
            }
        except Exception as e:
            logger.error(f"❌ Erreur évaluation réponse: {e}")
            # Fallback: scoring basique
            return {
                "question_id": question["question_id"],
                "score": 50.0,
                "feedback": "Évaluation en cours...",
                "key_points_covered": [],
                "improvements": ["Développer davantage la réponse"],
            }
    
    async def _generate_global_feedback(
        self,
        session: InterviewSession,
        answers_evaluation: List[Dict[str, Any]],
        overall_score: float,
    ) -> Dict[str, Any]:
        """Génère un feedback global pour l'entretien"""
        
        # Extraire les forces et faiblesses de chaque évaluation
        all_strengths = []
        all_weaknesses = []
        
        for eval_item in answers_evaluation:
            all_strengths.extend(eval_item.get("key_points_covered", []))
            all_weaknesses.extend(eval_item.get("improvements", []))
        
        prompt = f"""
Entretien pour: {session.job_title}
Score global: {overall_score:.1f}/100

Forces identifiées: {", ".join(all_strengths[:10])}
Axes d'amélioration: {", ".join(all_weaknesses[:10])}

Génère un feedback global en JSON:
{{
  "strengths": ["force1", "force2", "force3"],
  "weaknesses": ["faiblesse1", "faiblesse2"],
  "recommendations": ["recommandation1", "recommandation2", "recommandation3"]
}}

- strengths: 3 points forts principaux
- weaknesses: 2 axes d'amélioration
- recommendations: 3 conseils concrets pour progresser
"""
        
        try:
            result = await self.ai_service.generate_json(prompt)
            return result
        except Exception as e:
            logger.error(f"❌ Erreur génération feedback global: {e}")
            return {
                "strengths": ["Participation active", "Réponses fournies"],
                "weaknesses": ["Améliorer la clarté", "Approfondir les réponses"],
                "recommendations": [
                    "Préparer des exemples concrets",
                    "Structurer les réponses (STAR)",
                    "S'entraîner davantage",
                ],
            }
    
    def _calculate_grade(self, score: float) -> str:
        """Calcule la note en fonction du score"""
        if score >= 95:
            return "A+"
        elif score >= 90:
            return "A"
        elif score >= 85:
            return "A-"
        elif score >= 80:
            return "B+"
        elif score >= 75:
            return "B"
        elif score >= 70:
            return "B-"
        elif score >= 65:
            return "C+"
        elif score >= 60:
            return "C"
        elif score >= 55:
            return "C-"
        elif score >= 50:
            return "D"
        else:
            return "F"

