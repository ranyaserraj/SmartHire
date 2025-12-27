"""
Comparaison de vitesse entre llama3.2:1b et llama3.2:3b
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.interview_generator import InterviewGenerator


async def test_model(model_name: str):
    """Test avec un modèle spécifique"""
    print(f"\n{'='*60}")
    print(f"🧪 TEST avec {model_name}")
    print(f"{'='*60}")
    
    cv_text = "Développeur Full-Stack avec 3 ans d'expérience en Python, FastAPI, React."
    skills = ["Python", "FastAPI", "React", "PostgreSQL"]
    
    try:
        # Créer générateur avec modèle spécifique
        from app.services.local_ai_service import LocalAIService
        ai_service = LocalAIService(model=model_name)
        generator = InterviewGenerator(ai_service=ai_service)
        
        print(f"⏳ Génération de 4 questions...")
        start = time.time()
        
        result = await generator.generate_interview(
            cv_text=cv_text,
            skills=skills,
            experience_level="intermediaire",
            num_questions=4,
        )
        
        elapsed = time.time() - start
        
        print(f"✅ SUCCÈS en {elapsed:.1f} secondes")
        print(f"   Questions générées: {len(result.get('questions', []))}")
        
        if result.get('questions'):
            q = result['questions'][0]
            print(f"   Exemple: {q.get('question', 'N/A')[:80]}...")
        
        return elapsed
        
    except Exception as e:
        print(f"❌ Erreur avec {model_name}: {e}")
        if "not found" in str(e).lower():
            print(f"   💡 Installez-le: docker exec -it ollama ollama pull {model_name}")
        return None


async def main():
    print("🚀 COMPARAISON DE VITESSE DES MODÈLES LLAMA 3.2")
    print("=" * 60)
    
    # Test avec 3b (actuel)
    time_3b = await test_model("llama3.2:3b")
    
    # Test avec 1b (plus léger)
    time_1b = await test_model("llama3.2:1b")
    
    # Résumé
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ COMPARATIF")
    print("=" * 60)
    
    if time_3b:
        print(f"⚡ llama3.2:3b → {time_3b:.1f}s")
    else:
        print(f"❌ llama3.2:3b → ÉCHEC")
    
    if time_1b:
        print(f"⚡ llama3.2:1b → {time_1b:.1f}s")
        if time_3b:
            gain = ((time_3b - time_1b) / time_3b) * 100
            print(f"\n✅ GAIN avec 1b: {gain:.0f}% plus rapide!")
    else:
        print(f"❌ llama3.2:1b → ÉCHEC (modèle non installé)")
        print(f"\n💡 Pour installer llama3.2:1b:")
        print(f"   docker exec -it ollama ollama pull llama3.2:1b")


if __name__ == "__main__":
    asyncio.run(main())

