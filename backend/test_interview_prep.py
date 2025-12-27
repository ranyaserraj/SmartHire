"""
Script de test pour le système de préparation d'entretien avec Ollama.

Prérequis:
1. Ollama doit être démarré: docker run -d -p 11434:11434 ollama/ollama
2. Le modèle llama3.1 doit être téléchargé: ollama pull llama3.1
3. Le backend doit être démarré: uvicorn app.main:app --reload
"""

import asyncio
import json
import sys
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent))

from app.services.local_ai_service import LocalAIService
from app.services.interview_generator import InterviewGenerator


async def test_ollama_connection():
    """Test de connexion à Ollama"""
    print("=" * 60)
    print("🧪 TEST 1: Connexion à Ollama")
    print("=" * 60)
    
    ai_service = LocalAIService()
    
    try:
        # Test simple avec un prompt JSON
        prompt = """
        Tu es un assistant. Réponds en JSON avec ce format:
        {
            "status": "ok",
            "message": "Connexion réussie"
        }
        """
        
        result = await ai_service.generate_json(prompt)
        print(f"✅ Connexion Ollama réussie!")
        print(f"📋 Réponse: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return True
    except Exception as e:
        print(f"❌ Erreur de connexion à Ollama: {e}")
        print("\n💡 Vérifiez que:")
        print("   1. Ollama est démarré: docker ps | grep ollama")
        print("   2. Le modèle llama3.1 est installé: ollama list")
        print("   3. L'URL est correcte dans .env: OLLAMA_HOST=http://localhost:11434")
        return False


async def test_interview_generation():
    """Test de génération de questions d'entretien"""
    print("\n" + "=" * 60)
    print("🧪 TEST 2: Génération de questions d'entretien")
    print("=" * 60)
    
    # Données de test
    cv_text = """
    Développeur Full-Stack avec 3 ans d'expérience.
    Expert en Python, FastAPI, React, PostgreSQL.
    Expérience en développement d'APIs REST, gestion de bases de données,
    et développement frontend avec React.
    """
    
    skills = ["Python", "FastAPI", "React", "PostgreSQL", "Docker"]
    experience_level = "intermediaire"
    num_questions = 5
    
    print(f"📋 CV (résumé): {cv_text[:100]}...")
    print(f"🎯 Compétences: {', '.join(skills)}")
    print(f"📊 Niveau: {experience_level}")
    print(f"❓ Nombre de questions: {num_questions}")
    print("\n⏳ Génération en cours...")
    
    try:
        generator = InterviewGenerator()
        result = await generator.generate_interview(
            cv_text=cv_text,
            skills=skills,
            experience_level=experience_level,
            num_questions=num_questions,
        )
        
        print("\n✅ Questions générées avec succès!")
        print("\n" + "=" * 60)
        print("📊 RÉSUMÉ DU CANDIDAT")
        print("=" * 60)
        print(result.get("candidate_summary", "N/A"))
        
        print("\n" + "=" * 60)
        print("🎯 ZONES DE FOCUS")
        print("=" * 60)
        for area in result.get("focus_areas", []):
            print(f"  • {area}")
        
        print("\n" + "=" * 60)
        print("❓ QUESTIONS D'ENTRETIEN")
        print("=" * 60)
        
        questions = result.get("questions", [])
        for i, q in enumerate(questions, 1):
            print(f"\n📌 Question {i}:")
            print(f"   Compétence: {q.get('skill', 'N/A')}")
            print(f"   Difficulté: {q.get('difficulty', 'N/A')}")
            print(f"   Question: {q.get('question', 'N/A')}")
            if q.get('tips'):
                print(f"   💡 Conseils: {q.get('tips')}")
            if q.get('key_points'):
                print(f"   ✅ Points clés:")
                for point in q.get('key_points', []):
                    print(f"      • {point}")
        
        print(f"\n✅ {len(questions)} questions générées avec succès!")
        return True
        
    except Exception as e:
        print(f"\n❌ Erreur lors de la génération: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Exécute tous les tests"""
    print("\n🚀 DÉMARRAGE DES TESTS - SYSTÈME DE PRÉPARATION D'ENTRETIEN")
    print("=" * 60)
    
    # Test 1: Connexion Ollama
    connection_ok = await test_ollama_connection()
    
    if not connection_ok:
        print("\n❌ Les tests s'arrêtent ici. Corrigez la connexion Ollama d'abord.")
        return
    
    # Test 2: Génération de questions
    await test_interview_generation()
    
    print("\n" + "=" * 60)
    print("✅ TOUS LES TESTS TERMINÉS")
    print("=" * 60)
    print("\n💡 Prochaines étapes:")
    print("   1. Démarrez le backend: uvicorn app.main:app --reload")
    print("   2. Testez l'API: POST /api/v1/interview-prep/generate")
    print("   3. Utilisez un CV avec compétences extraites dans la DB")


if __name__ == "__main__":
    asyncio.run(main())

