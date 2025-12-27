"""
Test de vitesse avec les optimisations appliquées
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.interview_generator import InterviewGenerator


async def test():
    print("🚀 TEST DE VITESSE - OPTIMISATIONS ACTIVÉES")
    print("=" * 60)
    
    cv_text = "Développeur Full-Stack avec 3 ans d'expérience en Python, FastAPI, React."
    skills = ["Python", "FastAPI", "React"]
    
    print(f"🎯 Compétences: {', '.join(skills)}")
    print(f"❓ Questions: 4 (réduit de 6)")
    print(f"⚙️  Optimisations:")
    print(f"   - Prompt simplifié (moins de tokens)")
    print(f"   - num_predict=2000 (limite génération)")
    print(f"   - top_p=0.9 (réponses plus rapides)")
    print("\n⏳ Génération...\n")
    
    try:
        generator = InterviewGenerator()
        
        import time
        start = time.time()
        
        result = await generator.generate_interview(
            cv_text=cv_text,
            skills=skills,
            experience_level="intermediaire",
            num_questions=4,
        )
        
        elapsed = time.time() - start
        
        print(f"✅ SUCCÈS en {elapsed:.1f} secondes!")
        print(f"\n📊 Résumé: {result.get('candidate_summary', 'N/A')[:100]}...")
        print(f"\n❓ {len(result.get('questions', []))} questions générées")
        
        # Afficher une question exemple
        if result.get('questions'):
            q = result['questions'][0]
            print(f"\n📌 Exemple:")
            print(f"   {q.get('skill')}: {q.get('question')}")
        
        # Comparaison
        print("\n" + "=" * 60)
        print("📈 COMPARAISON")
        print("=" * 60)
        print(f"⏱️  Avant optimisation: ~48 secondes")
        print(f"⚡ Après optimisation: {elapsed:.1f} secondes")
        
        if elapsed < 48:
            gain = ((48 - elapsed) / 48) * 100
            print(f"✅ GAIN: {gain:.0f}% plus rapide!")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test())
    sys.exit(0 if success else 1)

