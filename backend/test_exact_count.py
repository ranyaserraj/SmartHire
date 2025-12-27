"""
Test que le système génère EXACTEMENT le nombre de questions demandées
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.interview_generator import InterviewGenerator


async def test_count(num_questions: int):
    """Test avec un nombre spécifique de questions"""
    print(f"\n{'='*60}")
    print(f"🧪 TEST: Génération de {num_questions} questions")
    print(f"{'='*60}")
    
    cv_text = """
    Développeur Full-Stack senior avec 5 ans d'expérience.
    Expert en Python, FastAPI, React, PostgreSQL, Docker, AWS, Git, CI/CD.
    """
    
    skills = ["Python", "FastAPI", "React", "PostgreSQL", "Docker"]
    
    try:
        generator = InterviewGenerator()
        
        result = await generator.generate_interview(
            cv_text=cv_text,
            skills=skills,
            experience_level="intermediaire",
            num_questions=num_questions,
        )
        
        questions = result.get("questions", [])
        actual_count = len(questions)
        
        print(f"\n📊 RÉSULTAT:")
        print(f"   Demandé: {num_questions} questions")
        print(f"   Obtenu:  {actual_count} questions")
        
        if actual_count == num_questions:
            print(f"   ✅ SUCCÈS: Nombre exact respecté!")
        else:
            print(f"   ❌ ÉCHEC: {actual_count} au lieu de {num_questions}")
        
        # Afficher les questions
        print(f"\n📝 Questions générées:")
        for i, q in enumerate(questions, 1):
            skill = q.get('skill', 'N/A')
            question_text = q.get('question', 'N/A')
            print(f"   {i}. [{skill}] {question_text[:60]}...")
        
        return actual_count == num_questions
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    print("🚀 TEST DE VALIDATION DU NOMBRE DE QUESTIONS")
    print("=" * 60)
    
    # Tests avec différents nombres
    test_cases = [3, 5, 8, 10]
    results = []
    
    for num in test_cases:
        success = await test_count(num)
        results.append((num, success))
    
    # Résumé
    print(f"\n{'='*60}")
    print("📊 RÉSUMÉ DES TESTS")
    print(f"{'='*60}")
    
    for num, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {num} questions")
    
    all_passed = all(success for _, success in results)
    
    if all_passed:
        print(f"\n🎉 TOUS LES TESTS SONT PASSÉS!")
    else:
        failed = sum(1 for _, success in results if not success)
        print(f"\n⚠️  {failed}/{len(results)} tests ont échoué")


if __name__ == "__main__":
    asyncio.run(main())

