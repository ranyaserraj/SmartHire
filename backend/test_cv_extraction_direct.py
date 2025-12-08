"""Test direct de l'extraction de CV"""
import os
import sys
from pathlib import Path

# Ajouter le répertoire au path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.cv_extractor_v3 import extractor_v3

# Chercher un fichier CV dans uploads/cvs
upload_dir = Path("uploads/cvs")
if not upload_dir.exists():
    upload_dir = Path("../uploads/cvs")

print(f"📁 Recherche dans: {upload_dir.absolute()}")

if upload_dir.exists():
    pdf_files = list(upload_dir.glob("*.pdf"))
    if pdf_files:
        test_file = pdf_files[0]
        print(f"🔍 Test avec: {test_file.absolute()}")
        print(f"✅ Fichier existe: {test_file.exists()}")
        print(f"📊 Taille: {test_file.stat().st_size} bytes")
        
        try:
            result = extractor_v3.extract_from_file(str(test_file.absolute()))
            print(f"\n✅ Extraction réussie!")
            print(f"📋 Résultat complet:")
            for key, value in result.items():
                if isinstance(value, list):
                    print(f"   - {key}: {len(value)} éléments")
                    if value and len(value) <= 5:
                        print(f"     Contenu: {value}")
                elif isinstance(value, str):
                    print(f"   - {key}: '{value}' (longueur: {len(value)})")
                else:
                    print(f"   - {key}: {value}")
            
            # Vérifier les champs spécifiques
            print(f"\n🔍 Vérification des champs:")
            print(f"   - nom: {result.get('nom', 'NON TROUVÉ')}")
            print(f"   - email: {result.get('email', 'NON TROUVÉ')}")
            print(f"   - telephone: {result.get('telephone', 'NON TROUVÉ')}")
            print(f"   - ville: {result.get('ville', 'NON TROUVÉ')}")
            print(f"   - competences_extraites: {len(result.get('competences_extraites', []))} compétences")
            
        except Exception as e:
            print(f"❌ Erreur lors de l'extraction: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"⚠️ Aucun fichier PDF trouvé dans {upload_dir}")
        print(f"📄 Fichiers présents: {list(upload_dir.glob('*'))[:10]}")
else:
    print(f"❌ Répertoire uploads/cvs n'existe pas")
    print(f"📁 Répertoires disponibles:")
    for p in Path(".").iterdir():
        if p.is_dir():
            print(f"   - {p}")

