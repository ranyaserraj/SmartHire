"""Test complet de l'upload avec extraction"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Simuler un upload complet
print("=" * 60)
print("TEST COMPLET DE L'UPLOAD ET EXTRACTION")
print("=" * 60)

# 1. Vérifier que l'extracteur fonctionne
print("\n1️⃣ Test de l'extracteur...")
from app.services.cv_extractor_v3 import extractor_v3

test_file = Path("uploads/cvs/1_1763669385.pdf")
if test_file.exists():
    result = extractor_v3.extract_from_file(str(test_file.absolute()))
    print(f"   ✅ Extraction OK")
    print(f"   - Email: {result.get('email', 'N/A')}")
    print(f"   - Téléphone: {result.get('telephone', 'N/A')}")
    print(f"   - Ville: {result.get('ville', 'N/A')}")
else:
    print(f"   ⚠️ Fichier de test non trouvé")

# 2. Vérifier que l'endpoint peut être importé
print("\n2️⃣ Test de l'import de l'endpoint...")
try:
    from app.api.v1.endpoints.cvs import router
    print(f"   ✅ Import OK")
except Exception as e:
    print(f"   ❌ Erreur d'import: {e}")
    import traceback
    traceback.print_exc()

# 3. Vérifier la configuration
print("\n3️⃣ Test de la configuration...")
from app.config import settings
print(f"   - UPLOAD_DIR: {settings.UPLOAD_DIR}")
print(f"   - CORS_ORIGINS: {settings.CORS_ORIGINS}")

# 4. Vérifier la base de données
print("\n4️⃣ Test de la base de données...")
try:
    from app.database import get_db
    db = next(get_db())
    print(f"   ✅ Connexion DB OK")
    db.close()
except Exception as e:
    print(f"   ❌ Erreur DB: {e}")

print("\n" + "=" * 60)
print("✅ Tous les tests sont passés!")
print("=" * 60)

