import json
import logging
from typing import Any, Dict, List, Optional

from app.services.local_ai_service import LocalAIService

logger = logging.getLogger(__name__)


class InterviewGenerator:
    """
    Génère des questions d'entretien personnalisées à partir des compétences du CV.
    """

    def __init__(self, ai_service: Optional[LocalAIService] = None):
        self.ai_service = ai_service or LocalAIService()

    async def generate_interview(
        self,
        cv_text: str,
        skills: List[str],
        experience_level: str = "intermediaire",
        num_questions: int = 6,
    ) -> Dict[str, Any]:
        if not skills:
            raise ValueError("Aucune compétence fournie pour générer les questions.")

        prompt = self._build_prompt(cv_text, skills, experience_level, num_questions)
        logger.info(
            "🎯 Génération d'entretien | skills=%d | niveau=%s | questions=%d",
            len(skills),
            experience_level,
            num_questions,
        )

        result = await self.ai_service.generate_json(prompt)

        # Validation minimale du schéma attendu
        if not isinstance(result, dict):
            raise RuntimeError("Réponse IA inattendue (format dict attendu).")

        questions = result.get("questions", [])
        if not questions:
            logger.warning("⚠️ Aucune question générée, prompt=%s", prompt[:200])
        
        # VALIDATION: S'assurer qu'on a le bon nombre de questions
        actual_count = len(questions)
        logger.info(f"📊 Questions générées: {actual_count}/{num_questions}")
        
        # Si pas assez de questions, compléter
        if actual_count < num_questions:
            logger.warning(f"⚠️ Seulement {actual_count} questions générées sur {num_questions} demandées")
            # Compléter avec des questions supplémentaires
            missing = num_questions - actual_count
            questions = await self._complete_questions(
                questions, skills, experience_level, missing, cv_text
            )
            result["questions"] = questions
        
        # Si trop de questions, tronquer
        elif actual_count > num_questions:
            logger.warning(f"⚠️ Trop de questions: {actual_count} au lieu de {num_questions}, troncature")
            result["questions"] = questions[:num_questions]
        
        logger.info(f"✅ Retour de {len(result.get('questions', []))} questions (demandé: {num_questions})")

        return result

    def _build_prompt(
        self,
        cv_text: str,
        skills: List[str],
        experience_level: str,
        num_questions: int,
    ) -> str:
        """
        Prompt orienté JSON strict pour Ollama.
        """
        skills_list = ", ".join(skills)
        template = {
            "candidate_summary": "",
            "focus_areas": [],
            "questions": [
                {
                    "skill": "",
                    "question": "",
                    "difficulty": "",
                    "tips": "",
                    "key_points": [],
                }
            ],
        }

        prompt = f"""
Tu dois générer EXACTEMENT {num_questions} questions d'entretien pour un candidat {experience_level}.

Compétences du candidat: {skills_list}
Extrait du CV: {cv_text[:800]}

IMPORTANT: Tu dois générer EXACTEMENT {num_questions} questions, ni plus ni moins.

Réponds en JSON valide avec ce format exact:

{json.dumps(template, indent=2)}

Règles STRICTES:
1. Génère EXACTEMENT {num_questions} questions (compte-les bien!)
2. Couvre les compétences principales ({skills_list})
3. Une question = une compétence (si plus de questions que de compétences, combine plusieurs compétences par question)
4. tips: 1 phrase courte et actionnable
5. key_points: maximum 3 points courts
6. difficulty: {experience_level}
7. Varie les types: technique, pratique, comportementale

Le tableau "questions" DOIT contenir EXACTEMENT {num_questions} éléments.
"""
        return prompt
    
    async def _complete_questions(
        self,
        existing_questions: List[Dict],
        skills: List[str],
        experience_level: str,
        num_missing: int,
        cv_text: str,
    ) -> List[Dict]:
        """
        Complète les questions manquantes si le modèle n'en a pas généré assez.
        """
        logger.info(f"🔄 Génération de {num_missing} questions supplémentaires...")
        
        # Compétences déjà couvertes
        covered_skills = {q.get("skill", "") for q in existing_questions if q.get("skill")}
        remaining_skills = [s for s in skills if s not in covered_skills]
        
        # Si pas assez de compétences restantes, réutiliser toutes les compétences
        if len(remaining_skills) < num_missing:
            remaining_skills = skills
        
        # Générer questions supplémentaires
        prompt = f"""
Génère EXACTEMENT {num_missing} questions d'entretien supplémentaires pour un candidat {experience_level}.

Compétences à couvrir: {', '.join(remaining_skills[:num_missing])}
CV: {cv_text[:500]}

IMPORTANT: Génère EXACTEMENT {num_missing} questions.

Réponds en JSON avec ce format:
{{
  "questions": [
    {{
      "skill": "nom_competence",
      "question": "question complète",
      "difficulty": "{experience_level}",
      "tips": "conseil court",
      "key_points": ["point1", "point2"]
    }}
  ]
}}

Le tableau "questions" DOIT contenir EXACTEMENT {num_missing} éléments.
"""
        
        try:
            result = await self.ai_service.generate_json(prompt)
            additional_questions = result.get("questions", [])
            
            # Combiner les questions
            all_questions = existing_questions + additional_questions
            logger.info(f"✅ {len(additional_questions)} questions supplémentaires ajoutées")
            
            return all_questions
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la complétion: {e}")
            # Retourner au moins les questions existantes
            return existing_questions


