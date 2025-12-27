"""
Script de test pour l'endpoint de matching CV-to-Offer
"""
import requests
import json

# Configuration
API_BASE = "http://localhost:8000/api/v1"

# 1. Login pour obtenir un token
print("🔐 Login...")
login_data = {
    "email": "test@test.com",  # Adapter avec vos credentials
    "password": "test123"
}

try:
    response = requests.post(f"{API_BASE}/auth/login", json=login_data)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Token obtenu: {token[:20]}...")
    else:
        print(f"❌ Erreur login: {response.status_code}")
        print(response.text)
        exit(1)
except Exception as e:
    print(f"❌ Erreur: {e}")
    exit(1)

# 2. Récupérer une offre pour test (ID 153 depuis les logs)
print(f"\n📋 Test endpoint: {API_BASE}/matching/match-cv-to-offer?job_offer_id=153")

headers = {"Authorization": f"Bearer {token}"}

try:
    response = requests.get(
        f"{API_BASE}/matching/match-cv-to-offer",
        params={"job_offer_id": 153},
        headers=headers
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Matching réussi!")
        print(f"📊 Total CVs analysés: {data['total_cvs_analysed']}")
        print(f"\n📈 Résultats:")
        
        for match in data['matches']:
            print(f"\n  CV: {match['cv_name']}")
            print(f"  Score: {match['match_score']}%")
            print(f"  ✅ Compétences matchées ({len(match['matched_skills'])}): {', '.join(match['matched_skills'][:3])}")
            print(f"  ⚠️  Compétences manquantes ({len(match['missing_skills'])}): {', '.join(match['missing_skills'][:3])}")
            print(f"  💡 Compétences bonus ({len(match['extra_skills'])}): {', '.join(match['extra_skills'][:3])}")
    else:
        print(f"❌ Erreur: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Erreur: {e}")

