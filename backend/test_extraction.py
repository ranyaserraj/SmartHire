"""Script de test pour vérifier l'extraction de CV"""
import os
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.cv_extractor_v3 import extractor_v3

# Test avec un fichier PDF si disponible
test_file = "uploads/cvs/test.pdf"

if os.path.exists(test_file):
    print(f"🔍 Test d'extraction avec: {test_file}")
    try:
        result = extractor_v3.extract_from_file(test_file)
        print(f"✅ Extraction réussie!")
        print(f"📊 Résultat:")
        print(f"   - Nom: {result.get('nom', 'N/A')}")
        print(f"   - Email: {result.get('email', 'N/A')}")
        print(f"   - Téléphone: {result.get('telephone', 'N/A')}")
        print(f"   - Ville: {result.get('ville', 'N/A')}")
        print(f"   - Compétences: {len(result.get('competences_extraites', []))}")
        print(f"   - Expériences: {len(result.get('experience', []))}")
        print(f"   - Formations: {len(result.get('formation', []))}")
        print(f"   - Langues: {len(result.get('langues', []))}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"⚠️ Fichier de test non trouvé: {test_file}")
    print(f"📁 Répertoire uploads/cvs existe: {os.path.exists('uploads/cvs')}")
    if os.path.exists('uploads/cvs'):
        files = os.listdir('uploads/cvs')
        print(f"📄 Fichiers dans uploads/cvs: {files[:5]}")  # Afficher les 5 premiers

