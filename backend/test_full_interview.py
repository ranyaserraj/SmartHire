"""
Test complet de génération d'entretien avec llama3.2:3b
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.interview_generator import InterviewGenerator


async def test():
    print("=" * 60)
    print("🧪 TEST COMPLET - GÉNÉRATION D'ENTRETIEN")
    print("=" * 60)
    
    # Données de test
    cv_text = """
    Développeur Full-Stack avec 3 ans d'expérience.
    Expert en Python, FastAPI, React, PostgreSQL.
    """
    
    skills = ["Python", "FastAPI", "React"]
    
    print(f"🎯 Compétences: {', '.join(skills)}")
    print(f"📊 Niveau: intermediaire")
    print(f"❓ Questions: 3")
    print("\n⏳ Génération en cours...\n")
    
    try:
        generator = InterviewGenerator()
        
        import time
        start = time.time()
        
        result = await generator.generate_interview(
            cv_text=cv_text,
            skills=skills,
            experience_level="intermediaire",
            num_questions=3,
        )
        
        elapsed = time.time() - start
        
        print(f"✅ Génération réussie en {elapsed:.1f} secondes!\n")
        print("=" * 60)
        print("📊 RÉSUMÉ")
        print("=" * 60)
        print(f"{result.get('candidate_summary', 'N/A')}\n")
        
        print("=" * 60)
        print("❓ QUESTIONS GÉNÉRÉES")
        print("=" * 60)
        
        questions = result.get("questions", [])
        for i, q in enumerate(questions, 1):
            print(f"\n📌 Question {i}:")
            print(f"   Compétence: {q.get('skill', 'N/A')}")
            print(f"   Difficulté: {q.get('difficulty', 'N/A')}")
            print(f"   Question: {q.get('question', 'N/A')}")
            if q.get('tips'):
                print(f"   💡 Tips: {q.get('tips')}")
            if q.get('key_points'):
                print(f"   ✅ Points clés: {', '.join(q.get('key_points', []))}")
        
        print(f"\n✅ {len(questions)} questions générées")
        print(f"⏱️  Temps total: {elapsed:.1f} secondes")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test())
    sys.exit(0 if success else 1)

