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
        job_offer_id: Optional[int] = None,
    ):
        self.session_id = session_id
        self.job_title = job_title
        self.company_name = company  # Alias pour compatibilité avec l'historique
        self.company = company
        self.job_offer_id = job_offer_id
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
            job_offer_id=None,  # Sera défini par l'endpoint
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
        """Évalue une réponse individuelle - Ollama analyse le contenu"""
        
        expected_keywords = question.get("expected_keywords", [])
        skill_assessed = question.get("skill_assessed", "")
        answer_clean = answer.strip()
        
        # Vérification minimale : réponse vide uniquement
        if not answer_clean:
            return {
                "question_id": question["question_id"],
                "score": 0.0,
                "feedback": "Aucune réponse fournie.",
                "key_points_covered": [],
                "improvements": ["Fournir une réponse à la question posée"],
            }
        
        # Laisser Ollama analyser le CONTENU sémantique
        prompt = f"""
Tu es un RECRUTEUR PROFESSIONNEL STRICT évaluant un entretien d'embauche.

CONTEXTE:
Poste: {job_title}
Compétence évaluée: {skill_assessed}

QUESTION POSÉE AU CANDIDAT:
"{question["question_text"]}"

MOTS-CLÉS/CONCEPTS ATTENDUS DANS UNE BONNE RÉPONSE:
{", ".join(expected_keywords)}

RÉPONSE DU CANDIDAT:
"{answer}"

===== TON RÔLE D'ÉVALUATEUR =====

Analyse le CONTENU RÉEL et la PERTINENCE de cette réponse.

QUESTIONS À TE POSER:
1. Le candidat répond-il VRAIMENT à la question posée ?
2. La réponse contient-elle des informations CONCRÈTES et PROFESSIONNELLES ?
3. Le candidat démontre-t-il une COMPRÉHENSION réelle du sujet ?
4. Y a-t-il des EXEMPLES, des DÉTAILS, ou de l'EXPÉRIENCE mentionnés ?
5. Les mots-clés attendus sont-ils présents et bien utilisés ?

EXEMPLES DE MAUVAISES RÉPONSES (Score 0-15%):
- "bla bla bla" → Score: 0 (non-sens complet)
- "je sais pas" → Score: 0 (refuse de répondre)
- "oui" → Score: 5 (trop court, aucun contenu)
- "je pense que c'est bien" → Score: 10 (vague, aucun détail)
- Répétition de la question sans réponse → Score: 10

EXEMPLES DE RÉPONSES MÉDIOCRES (Score 20-40%):
- "J'ai de l'expérience dans ce domaine" → Score: 25 (trop général)
- "Je sais faire ça" → Score: 20 (aucun détail)
- "C'est important pour le travail" → Score: 30 (évidence, pas de fond)

EXEMPLES DE RÉPONSES ACCEPTABLES (Score 45-65%):
- "J'ai travaillé 2 ans comme développeur" → Score: 50 (information mais peu de détails)
- "Je connais Python et JavaScript" → Score: 55 (répond partiellement, manque d'exemples)

EXEMPLES DE BONNES RÉPONSES (Score 70-85%):
- "J'ai développé une API REST avec FastAPI pendant 2 ans, gérant 10000 requêtes/jour" → Score: 75
- "Chez X, j'ai dirigé une équipe de 5 dev en appliquant Scrum avec sprints de 2 semaines" → Score: 80

EXEMPLES D'EXCELLENTES RÉPONSES (Score 90-100%):
- Réponse structurée avec contexte, actions, résultats mesurables, tous les mots-clés présents → Score: 95

===== FORMAT DE RÉPONSE =====

Réponds STRICTEMENT en JSON:
{{
  "score": [un nombre de 0 à 100],
  "feedback": "Explication HONNÊTE de ton évaluation en 1-2 phrases",
  "key_points_covered": ["point positif 1", "point positif 2"],
  "improvements": ["amélioration précise 1", "amélioration précise 2"]
}}

RÈGLES STRICTES:
- Si la réponse est du non-sens (bla bla, test, etc): score = 0-5
- Si la réponse ne répond PAS à la question: score maximum 20
- Si la réponse est vague sans détails: score maximum 40
- Sois HONNÊTE et RIGOUREUX dans ton évaluation
- N'aie pas peur de donner des scores bas si la réponse est mauvaise

ÉVALUE MAINTENANT:
"""
        
        try:
            result = await self.ai_service.generate_json(prompt)
            score = float(result.get("score", 20))
            
            # Clamp le score entre 0 et 100
            score = max(0.0, min(100.0, score))
            
            return {
                "question_id": question["question_id"],
                "score": score,
                "feedback": result.get("feedback", "Réponse à améliorer."),
                "key_points_covered": result.get("key_points_covered", []),
                "improvements": result.get("improvements", ["Fournir une réponse plus détaillée et professionnelle"]),
            }
        except Exception as e:
            logger.error(f"❌ Erreur évaluation réponse: {e}")
            # Fallback conservateur
            return {
                "question_id": question["question_id"],
                "score": 20.0,
                "feedback": "Erreur technique lors de l'évaluation. Réponse à revoir.",
                "key_points_covered": [],
                "improvements": ["Fournir une réponse structurée avec des exemples concrets"],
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
        
        # Construire un résumé des questions et réponses
        qa_summary = []
        for i, (question, eval_item) in enumerate(zip(session.questions, answers_evaluation), 1):
            answer_text = session.answers.get(question["question_id"], "Pas de réponse")
            qa_summary.append(f"Q{i}: {question['question_text']}\nRéponse: {answer_text[:100]}...\nScore: {eval_item['score']:.0f}%")
        
        prompt = f"""
Tu es un CONSULTANT RH qui doit rédiger un feedback complet après un entretien d'embauche.

===== CONTEXTE DE L'ENTRETIEN =====
Poste: {session.job_title}
Entreprise: {session.company}
Score global obtenu: {overall_score:.1f}/100
Nombre de questions: {len(session.questions)}

===== RÉSUMÉ DES RÉPONSES =====
{chr(10).join(qa_summary[:5])}

===== POINTS POSITIFS OBSERVÉS =====
{chr(10).join(f"• {s}" for s in all_strengths[:15]) if all_strengths else "Aucun point fort identifié"}

===== AXES D'AMÉLIORATION OBSERVÉS =====
{chr(10).join(f"• {w}" for w in all_weaknesses[:15]) if all_weaknesses else "Plusieurs aspects à améliorer"}

===== TA MISSION =====

En tant que consultant RH, tu dois analyser cet entretien et produire un feedback global professionnel et personnalisé.

ATTENTION: Ne génère JAMAIS de valeurs génériques comme "force1", "recommandation1", etc.
Tu dois rédiger de VRAIES observations basées sur les réponses du candidat.

Réponds en JSON avec cette structure:
{{
  "strengths": [
    "Point fort réel et spécifique 1",
    "Point fort réel et spécifique 2", 
    "Point fort réel et spécifique 3"
  ],
  "weaknesses": [
    "Axe d'amélioration précis 1",
    "Axe d'amélioration précis 2"
  ],
  "recommendations": [
    "Conseil concret et actionnable 1",
    "Conseil concret et actionnable 2",
    "Conseil concret et actionnable 3"
  ]
}}

===== EXEMPLES DE BON FEEDBACK =====

MAUVAIS (générique):
{{
  "strengths": ["force1", "bonne communication"],
  "weaknesses": ["faiblesse1"],
  "recommendations": ["recommandation1"]
}}

BON (spécifique et basé sur les réponses):
{{
  "strengths": [
    "Démontre une bonne compréhension des concepts de base du poste",
    "Apporte des exemples concrets tirés de son expérience précédente",
    "Montre de l'enthousiasme et de la motivation pour le rôle"
  ],
  "weaknesses": [
    "Manque de détails techniques dans les réponses sur les outils spécifiques",
    "Pourrait mieux structurer ses réponses en utilisant la méthode STAR"
  ],
  "recommendations": [
    "Approfondir ses connaissances techniques sur les outils mentionnés dans l'offre",
    "Préparer 3-4 exemples concrets de projets réussis avec des résultats mesurables",
    "Pratiquer la méthode STAR (Situation, Tâche, Action, Résultat) pour structurer les réponses"
  ]
}}

===== RÈGLES IMPORTANTES =====
1. Base-toi sur le score et les réponses RÉELLES du candidat
2. Sois SPÉCIFIQUE et PERSONNALISÉ dans ton feedback
3. Si le score est bas (<40%), sois honnête sur les faiblesses
4. Si le score est élevé (>70%), valorise les points forts
5. Les recommandations doivent être CONCRÈTES et ACTIONNABLES
6. N'invente PAS d'informations, base-toi sur ce qui a été observé

GÉNÈRE MAINTENANT LE FEEDBACK PROFESSIONNEL:
"""
        
        try:
            result = await self.ai_service.generate_json(prompt)
            
            # Validation: vérifier qu'il n'y a pas de valeurs génériques
            strengths = result.get("strengths", [])
            weaknesses = result.get("weaknesses", [])
            recommendations = result.get("recommendations", [])
            
            # Filtrer les valeurs génériques
            generic_patterns = ["force1", "force2", "force3", "faiblesse1", "faiblesse2", 
                              "recommandation1", "recommandation2", "recommandation3",
                              "point1", "point2", "amélioration1"]
            
            strengths = [s for s in strengths if not any(p in s.lower() for p in generic_patterns)]
            weaknesses = [w for w in weaknesses if not any(p in w.lower() for p in generic_patterns)]
            recommendations = [r for r in recommendations if not any(p in r.lower() for p in generic_patterns)]
            
            # Si tout a été filtré, utiliser le fallback
            if not strengths or not weaknesses or not recommendations:
                logger.warning("⚠️ Feedback générique détecté, utilisation du fallback")
                return self._generate_fallback_feedback(overall_score)
            
            return {
                "strengths": strengths[:3],
                "weaknesses": weaknesses[:2],
                "recommendations": recommendations[:3]
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur génération feedback global: {e}")
            return self._generate_fallback_feedback(overall_score)
    
    def _generate_fallback_feedback(self, score: float) -> Dict[str, Any]:
        """Génère un feedback de secours basé sur le score"""
        if score >= 70:
            return {
                "strengths": [
                    "Bonnes bases de connaissances démontrées",
                    "Capacité à fournir des réponses structurées",
                    "Compréhension globale du poste"
                ],
                "weaknesses": [
                    "Quelques réponses pourraient être plus détaillées",
                    "Certains exemples concrets manquent de précision"
                ],
                "recommendations": [
                    "Continuer à enrichir ses exemples avec des données chiffrées",
                    "Pratiquer la méthode STAR pour structurer les réponses",
                    "Se préparer sur les aspects techniques spécifiques du poste"
                ]
            }
        elif score >= 40:
            return {
                "strengths": [
                    "Participation active à l'entretien",
                    "Quelques bonnes idées exprimées",
                    "Motivation pour le poste"
                ],
                "weaknesses": [
                    "Manque de détails et d'exemples concrets dans les réponses",
                    "Connaissances techniques à approfondir"
                ],
                "recommendations": [
                    "Préparer des exemples concrets de projets ou situations vécues",
                    "Approfondir les compétences techniques requises pour le poste",
                    "S'entraîner à structurer ses réponses de manière claire"
                ]
            }
        else:
            return {
                "strengths": [
                    "Présence à l'entretien",
                    "Ouverture au dialogue"
                ],
                "weaknesses": [
                    "Réponses trop courtes ou imprécises",
                    "Manque de préparation sur les sujets clés du poste",
                    "Peu d'exemples concrets fournis"
                ],
                "recommendations": [
                    "Bien se préparer avant l'entretien en révisant les bases du poste",
                    "Préparer au minimum 3-4 exemples concrets de réalisations",
                    "Pratiquer avec des simulations d'entretien",
                    "Approfondir significativement ses connaissances techniques"
                ]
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

