"""
Test de l'API des offres d'emploi
"""
import requests

API_BASE = "http://localhost:8000/api/v1"

def test_recommended_jobs():
    """Test de récupération des offres recommandées"""
    print("=" * 60)
    print("🧪 TEST: GET /jobs/recommended")
    print("=" * 60)
    
    try:
        response = requests.get(f"{API_BASE}/jobs/recommended?limit=5")
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            jobs = response.json()
            print(f"✅ {len(jobs)} offres récupérées\n")
            
            for i, job in enumerate(jobs[:3], 1):
                print(f"{i}. {job['titre']}")
                print(f"   Entreprise: {job['entreprise']}")
                print(f"   Ville: {job['ville']}")
                print(f"   Score: {job['scoreML']}% match")
                print(f"   Compétences: {', '.join(job.get('competences', [])[:3])}")
                print(f"   Publié: {job['datePublication']}")
                print()
            
            return True
        else:
            print(f"❌ Erreur: {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter au backend")
        print("   Assurez-vous que le backend est démarré sur http://localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


def test_search_jobs():
    """Test de recherche d'offres"""
    print("\n" + "=" * 60)
    print("🧪 TEST: GET /jobs/search")
    print("=" * 60)
    
    try:
        # Recherche par ville
        response = requests.get(f"{API_BASE}/jobs/search?ville=Casablanca&limit=5")
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            jobs = response.json()
            print(f"✅ {len(jobs)} offres trouvées à Casablanca\n")
            
            for i, job in enumerate(jobs[:2], 1):
                print(f"{i}. {job['titre']} - {job['entreprise']}")
            
            return True
        else:
            print(f"❌ Erreur: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


def test_get_job_details():
    """Test de récupération des détails d'une offre"""
    print("\n" + "=" * 60)
    print("🧪 TEST: GET /jobs/{id}")
    print("=" * 60)
    
    try:
        # Récupérer d'abord une offre pour avoir un ID
        response = requests.get(f"{API_BASE}/jobs/recommended?limit=1")
        
        if response.status_code == 200:
            jobs = response.json()
            if jobs:
                job_id = jobs[0]['id']
                
                # Récupérer les détails
                detail_response = requests.get(f"{API_BASE}/jobs/{job_id}")
                
                if detail_response.status_code == 200:
                    job = detail_response.json()
                    print(f"✅ Détails de l'offre #{job_id}")
                    print(f"   Titre: {job['titre']}")
                    print(f"   Description: {job['description'][:100]}...")
                    print(f"   Source: {job['source']}")
                    print(f"   URL: {job['url'][:50]}...")
                    return True
                else:
                    print(f"❌ Erreur: {detail_response.status_code}")
                    return False
            else:
                print("⚠️  Aucune offre dans la base de données")
                return True
        else:
            print(f"❌ Erreur: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


if __name__ == "__main__":
    print("\n🚀 TEST DE L'API DES OFFRES D'EMPLOI\n")
    
    results = []
    
    # Test 1: Offres recommandées
    results.append(("Offres recommandées", test_recommended_jobs()))
    
    # Test 2: Recherche d'offres
    results.append(("Recherche d'offres", test_search_jobs()))
    
    # Test 3: Détails d'une offre
    results.append(("Détails d'une offre", test_get_job_details()))
    
    # Résumé
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 60)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(success for _, success in results)
    
    if all_passed:
        print("\n🎉 TOUS LES TESTS SONT PASSÉS!")
        print("\n💡 Vous pouvez maintenant tester l'interface web:")
        print("   http://localhost:3000/dashboard")
    else:
        failed = sum(1 for _, success in results if not success)
        print(f"\n⚠️  {failed}/{len(results)} tests ont échoué")

