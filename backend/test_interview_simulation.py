"""
Script de test pour la simulation d'entretien
"""
import asyncio
import sys
from pathlib import Path

# Ajouter le dossier backend au PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent))

from app.services.whisper_service import WhisperService
from app.services.interview_evaluator import InterviewEvaluator
from app.services.local_ai_service import LocalAIService


async def test_services_health():
    """Teste la disponibilité des services"""
    print("=" * 60)
    print("🔍 VÉRIFICATION DES SERVICES")
    print("=" * 60)
    
    # Test Whisper
    print("\n1️⃣ Service Whisper (OpenAI)")
    whisper = WhisperService()
    is_available, error = whisper.is_available()
    
    if is_available:
        print("   ✅ Whisper disponible")
    else:
        print(f"   ❌ Whisper non disponible: {error}")
    
    # Test Ollama
    print("\n2️⃣ Service Ollama (Local AI)")
    ollama = LocalAIService()
    is_healthy, error = await ollama.check_health()
    
    if is_healthy:
        print("   ✅ Ollama disponible")
    else:
        print(f"   ❌ Ollama non disponible: {error}")
    
    return is_available and is_healthy


async def test_interview_generation():
    """Teste la génération d'un entretien"""
    print("\n" + "=" * 60)
    print("🎯 TEST DE GÉNÉRATION D'ENTRETIEN")
    print("=" * 60)
    
    evaluator = InterviewEvaluator()
    
    # Données de test
    job_title = "Développeur Full Stack"
    company = "TechCorp"
    job_description = """
    Nous recherchons un développeur Full Stack expérimenté pour rejoindre notre équipe.
    Vous travaillerez sur des applications web modernes avec React, Node.js et PostgreSQL.
    """
    required_skills = ["React", "Node.js", "PostgreSQL", "TypeScript", "REST API"]
    
    print(f"\n📋 Poste: {job_title}")
    print(f"🏢 Entreprise: {company}")
    print(f"🔧 Compétences: {', '.join(required_skills)}")
    print(f"\n⏳ Génération de 3 questions...")
    
    try:
        result = await evaluator.generate_interview_for_job(
            job_title=job_title,
            company=company,
            job_description=job_description,
            required_skills=required_skills,
            num_questions=3,
        )
        
        print(f"\n✅ Session créée: {result['session_id'][:8]}...")
        print(f"📝 {result['total_questions']} questions générées\n")
        
        for i, question in enumerate(result['questions'], 1):
            print(f"Question {i}:")
            print(f"  📌 {question['question_text']}")
            print(f"  🎯 Compétence: {question['skill_assessed']}")
            print(f"  📊 Difficulté: {question['difficulty']}")
            if question.get('expected_keywords'):
                print(f"  🔑 Mots-clés: {', '.join(question['expected_keywords'][:5])}")
            print()
        
        return result
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None


async def test_answer_evaluation(session_data):
    """Teste l'évaluation d'une réponse"""
    if not session_data:
        print("\n⚠️ Pas de session disponible pour tester l'évaluation")
        return
    
    print("\n" + "=" * 60)
    print("📊 TEST D'ÉVALUATION")
    print("=" * 60)
    
    evaluator = InterviewEvaluator()
    
    # Simuler des réponses
    answers = [
        "J'ai 3 ans d'expérience avec React. J'ai travaillé sur plusieurs projets utilisant les hooks, le context API et Redux. J'ai notamment développé un dashboard analytique avec des composants réutilisables.",
        "Pour Node.js, j'ai créé plusieurs API REST avec Express. J'utilise des middlewares pour l'authentification JWT, la validation des données avec Joi, et je structure mes projets en couches (routes, controllers, services).",
        "Concernant PostgreSQL, j'ai de l'expérience avec les requêtes complexes, les jointures, les index et les transactions. J'utilise aussi des ORM comme Sequelize ou TypeORM pour simplifier les interactions.",
    ]
    
    print(f"\n📝 Simulation de réponses pour {len(answers)} questions...")
    
    # Ajouter les réponses
    for i, answer in enumerate(answers, 1):
        evaluator.add_answer(session_data['session_id'], i, answer)
        print(f"   ✅ Réponse {i} enregistrée ({len(answer)} caractères)")
    
    # Évaluer
    print(f"\n⏳ Évaluation en cours...")
    
    try:
        evaluation = await evaluator.evaluate_interview(session_data['session_id'])
        
        print(f"\n{'=' * 60}")
        print(f"🎓 RÉSULTATS DE L'ENTRETIEN")
        print(f"{'=' * 60}")
        
        print(f"\n📊 Score global: {evaluation['overall_score']:.1f}/100")
        print(f"🎯 Note: {evaluation['grade']}")
        print(f"{'✅ RÉUSSI' if evaluation['passed'] else '❌ ÉCHOUÉ'}")
        
        print(f"\n💪 Points forts:")
        for strength in evaluation['strengths']:
            print(f"   ✓ {strength}")
        
        print(f"\n📈 Axes d'amélioration:")
        for weakness in evaluation['weaknesses']:
            print(f"   → {weakness}")
        
        print(f"\n💡 Recommandations:")
        for i, rec in enumerate(evaluation['recommendations'], 1):
            print(f"   {i}. {rec}")
        
        print(f"\n{'=' * 60}")
        print(f"📝 DÉTAIL PAR QUESTION")
        print(f"{'=' * 60}")
        
        for answer_eval in evaluation['answers_evaluation']:
            q_id = answer_eval['question_id']
            question = session_data['questions'][q_id - 1]
            
            print(f"\nQuestion {q_id}: {question['question_text'][:60]}...")
            print(f"   Score: {answer_eval['score']:.0f}/100")
            print(f"   Feedback: {answer_eval['feedback']}")
            
            if answer_eval['key_points_covered']:
                print(f"   ✓ Points couverts: {', '.join(answer_eval['key_points_covered'][:3])}")
            
            if answer_eval['improvements']:
                print(f"   → À améliorer: {', '.join(answer_eval['improvements'][:2])}")
        
        print(f"\n{'=' * 60}\n")
        
    except Exception as e:
        print(f"❌ Erreur lors de l'évaluation: {e}")


async def main():
    """Fonction principale"""
    print("\n🚀 TEST DU SYSTÈME DE SIMULATION D'ENTRETIEN\n")
    
    # 1. Vérifier les services
    services_ok = await test_services_health()
    
    if not services_ok:
        print("\n⚠️ Certains services ne sont pas disponibles.")
        print("   Consultez GUIDE_INTERVIEW_SIMULATION.md pour la configuration.\n")
        return
    
    # 2. Tester la génération
    session_data = await test_interview_generation()
    
    # 3. Tester l'évaluation
    await test_answer_evaluation(session_data)
    
    print("✅ Tests terminés!\n")


if __name__ == "__main__":
    asyncio.run(main())

