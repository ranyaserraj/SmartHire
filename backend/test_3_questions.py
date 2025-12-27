"""
Test avec 3 questions (optimisation finale)
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.interview_generator import InterviewGenerator


async def main():
    print("🚀 TEST FINAL - 3 QUESTIONS OPTIMISÉES")
    print("=" * 60)
    
    cv_text = "Développeur Full-Stack avec 3 ans d'expérience en Python, FastAPI, React."
    skills = ["Python", "FastAPI", "React"]
    
    print(f"🎯 Compétences: {', '.join(skills)}")
    print(f"❓ Questions: 3 (optimisé)")
    print(f"🤖 Modèle: llama3.2:3b")
    print("\n⏳ Génération...\n")
    
    try:
        generator = InterviewGenerator()
        start = time.time()
        
        result = await generator.generate_interview(
            cv_text=cv_text,
            skills=skills,
            experience_level="intermediaire",
            num_questions=3,
        )
        
        elapsed = time.time() - start
        questions = result.get('questions', [])
        
        print(f"✅ SUCCÈS en {elapsed:.1f} secondes!")
        print(f"\n📊 {len(questions)} questions générées:\n")
        
        for i, q in enumerate(questions, 1):
            print(f"{i}. [{q.get('skill')}] {q.get('question')}")
            if q.get('tips'):
                print(f"   💡 {q.get('tips')}")
            print()
        
        print("=" * 60)
        print("📈 COMPARAISON")
        print("=" * 60)
        print(f"⏱️  Avec 6 questions: ~60-70s")
        print(f"⏱️  Avec 4 questions: ~48-50s")
        print(f"⚡ Avec 3 questions: {elapsed:.1f}s")
        
        if elapsed < 40:
            print(f"\n🎉 OBJECTIF ATTEINT: < 40 secondes!")
        elif elapsed < 50:
            print(f"\n✅ TRÈS BON: < 50 secondes!")
        else:
            print(f"\n⚠️  Encore améliorable")
        
        print(f"\n💡 Pour encore plus rapide:")
        print(f"   - GPU NVIDIA: ~10-15s")
        print(f"   - Cloud API (Groq): < 5s")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

