"""
Test direct de l'endpoint interview-prep
"""
import requests
import json

# Test avec un faux token (pour voir si l'endpoint est accessible)
url = "http://localhost:8000/api/v1/interview-prep/generate"

print("=" * 60)
print("🧪 TEST DE L'ENDPOINT INTERVIEW-PREP")
print("=" * 60)
print(f"📍 URL: {url}")
print()

# Test de base - vérifier que l'endpoint existe
try:
    response = requests.options(url)
    print(f"✅ Endpoint accessible (OPTIONS): {response.status_code}")
except Exception as e:
    print(f"❌ Erreur lors de la connexion à l'endpoint: {e}")
    print("   Le backend n'est peut-être pas démarré")

print()
print("💡 Pour tester complètement:")
print("   1. Assurez-vous que le backend est démarré")
print("   2. Obtenez un token JWT valide")
print("   3. Faites un POST avec un cv_id valide")

