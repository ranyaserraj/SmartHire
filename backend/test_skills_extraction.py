"""
Script de test pour vérifier l'extraction de compétences
Utilise les fichiers resume_skills_complete_fr.json et resume_skills_complete.json
"""
import sys
from pathlib import Path

# Ajouter le chemin du module
sys.path.insert(0, str(Path(__file__).parent))

from app.services.skills_loader import get_skills_loader
from app.services.cv_extractor_v3 import extractor_v3


def test_skills_loader():
    """Test 1: Vérifier le chargement des compétences"""
    print("="*70)
    print("TEST 1: Chargement du dataset de compétences")
    print("="*70)
    
    loader = get_skills_loader()
    stats = loader.get_stats()
    
    print(f"\n📊 Statistiques du dataset:")
    print(f"   - Total compétences: {stats['total_skills']}")
    print(f"   - Compétences techniques: {stats['technical_skills']}")
    print(f"   - Soft skills: {stats['soft_skills']}")
    
    # Vérifier que le dataset est bien chargé
    if stats['total_skills'] > 2000:
        print("\n✅ Dataset multi-domaines chargé avec succès!")
    else:
        print("\n⚠️  Dataset minimal chargé (problème de chargement)")
    
    return loader


def test_skill_detection(loader):
    """Test 2: Vérifier la détection de compétences"""
    print("\n" + "="*70)
    print("TEST 2: Détection de compétences dans un texte")
    print("="*70)
    
    # Texte de test avec plusieurs compétences
    test_text = """
    Compétences techniques:
    - Python, Java, JavaScript, C++
    - Machine Learning, Deep Learning, NLP
    - SQL, PostgreSQL, MongoDB
    - React, Angular, Django, Flask
    - Docker, Kubernetes, AWS, Azure
    - Git, CI/CD, Agile, Scrum
    
    Compétences transversales:
    - Leadership et gestion d'équipe
    - Communication interpersonnelle
    - Résolution de problèmes
    - Gestion de projet
    - Pensée critique et analytique
    """
    
    results = loader.search_skills(test_text, threshold=80)
    
    print(f"\n🔍 Compétences techniques trouvées ({len(results['technical'])}):")
    for i, skill in enumerate(results['technical'][:10], 1):
        print(f"   {i}. {skill}")
    if len(results['technical']) > 10:
        print(f"   ... et {len(results['technical']) - 10} autres")
    
    print(f"\n🔍 Soft skills trouvées ({len(results['soft'])}):")
    for i, skill in enumerate(results['soft'][:10], 1):
        print(f"   {i}. {skill}")
    if len(results['soft']) > 10:
        print(f"   ... et {len(results['soft']) - 10} autres")
    
    # Vérifier qu'on trouve au moins quelques compétences
    if len(results['technical']) >= 5 and len(results['soft']) >= 2:
        print("\n✅ Détection de compétences fonctionne correctement!")
    else:
        print("\n⚠️  Peu de compétences détectées")
    
    return results


def test_fuzzy_matching(loader):
    """Test 3: Vérifier le fuzzy matching"""
    print("\n" + "="*70)
    print("TEST 3: Fuzzy matching (variations et typos)")
    print("="*70)
    
    test_cases = [
        "Je maîtrise python et javascrip",  # typo
        "Expérience en machine lerning",    # typo
        "Compétences: react, angular",      # minuscules
        "JAVA, C++, SQL",                   # majuscules
        "Gestion d'équipe et leadership",   # variations
    ]
    
    for i, test in enumerate(test_cases, 1):
        results = loader.search_skills(test, threshold=75)
        found = len(results['technical']) + len(results['soft'])
        print(f"\n   Test {i}: \"{test}\"")
        print(f"   → {found} compétence(s) détectée(s)")
        if results['technical']:
            print(f"      Technical: {', '.join(results['technical'][:3])}")
        if results['soft']:
            print(f"      Soft: {', '.join(results['soft'][:3])}")
    
    print("\n✅ Fuzzy matching testé")


def test_cv_extraction():
    """Test 4: Test d'extraction complète sur un CV"""
    print("\n" + "="*70)
    print("TEST 4: Extraction complète d'un CV")
    print("="*70)
    
    # Simuler un CV
    fake_cv_text = """
    JEAN DUPONT
    Développeur Full Stack
    
    jean.dupont@email.com
    +33 6 12 34 56 78
    Paris, France
    
    COMPÉTENCES TECHNIQUES
    
    Langages: Python, JavaScript, Java, TypeScript
    Frontend: React, Angular, Vue.js, HTML5, CSS3
    Backend: Django, Flask, Node.js, Express
    Data: SQL, PostgreSQL, MongoDB, Redis
    ML/AI: Machine Learning, Deep Learning, TensorFlow, PyTorch
    DevOps: Docker, Kubernetes, AWS, CI/CD, Git
    Outils: Jira, Agile, Scrum
    
    COMPÉTENCES PROFESSIONNELLES
    
    - Leadership et management d'équipe
    - Communication interpersonnelle
    - Gestion de projet
    - Résolution de problèmes complexes
    - Pensée analytique et critique
    
    EXPÉRIENCE PROFESSIONNELLE
    
    Senior Developer - Tech Corp
    2020 - Présent
    - Développement d'applications web avec React et Django
    - Gestion d'une équipe de 5 développeurs
    - Mise en place de pipelines CI/CD
    
    FORMATION
    
    Master en Informatique
    Université Paris-Saclay, 2018
    """
    
    # Extraire les compétences
    lines = fake_cv_text.split('\n')
    result = extractor_v3._parse_cv_text(fake_cv_text, lines)
    
    print(f"\n📄 Informations extraites:")
    print(f"   Nom: {result['nom']}")
    print(f"   Email: {result['email']}")
    print(f"   Téléphone: {result['telephone']}")
    print(f"   Ville: {result['ville']}")
    
    print(f"\n🎯 Compétences extraites ({len(result['competences_extraites'])}):")
    for i, skill in enumerate(result['competences_extraites'][:15], 1):
        print(f"   {i}. {skill}")
    if len(result['competences_extraites']) > 15:
        print(f"   ... et {len(result['competences_extraites']) - 15} autres")
    
    print(f"\n💼 Expériences: {len(result['experience'])}")
    print(f"🎓 Formations: {len(result['formation'])}")
    print(f"🌐 Langues: {len(result['langues'])}")
    
    if len(result['competences_extraites']) >= 10:
        print("\n✅ Extraction complète fonctionnelle!")
    else:
        print("\n⚠️  Peu de compétences extraites")


def test_french_skills(loader):
    """Test 5: Vérifier les compétences françaises"""
    print("\n" + "="*70)
    print("TEST 5: Compétences en français")
    print("="*70)
    
    french_text = """
    Compétences:
    - Gestion de projet Agile
    - Développement Web
    - Apprentissage automatique
    - Traitement du langage naturel
    - Base de données relationnelle
    - Visualisation des données
    - Communication interpersonnelle
    - Résolution de problèmes
    - Travail d'équipe
    """
    
    results = loader.search_skills(french_text, threshold=80)
    total = len(results['technical']) + len(results['soft'])
    
    print(f"\n🇫🇷 Compétences détectées en français: {total}")
    print(f"   Technical: {len(results['technical'])}")
    print(f"   Soft: {len(results['soft'])}")
    
    if total >= 5:
        print("\n✅ Détection en français fonctionne!")
    else:
        print("\n⚠️  Peu de compétences françaises détectées")


def main():
    """Exécuter tous les tests"""
    print("\n🚀 TESTS D'EXTRACTION DE COMPÉTENCES")
    print("="*70)
    print("Dataset: resume_skills_complete_fr.json & resume_skills_complete.json")
    print("="*70)
    
    try:
        # Test 1: Chargement
        loader = test_skills_loader()
        
        # Test 2: Détection basique
        test_skill_detection(loader)
        
        # Test 3: Fuzzy matching
        test_fuzzy_matching(loader)
        
        # Test 4: Extraction CV complète
        test_cv_extraction()
        
        # Test 5: Compétences françaises
        test_french_skills(loader)
        
        print("\n" + "="*70)
        print("✅ TOUS LES TESTS TERMINÉS")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

