"""Script de debug pour tester l'upload et l'extraction"""
import sys
from pathlib import Path

# Ajouter le répertoire au path
sys.path.insert(0, str(Path(__file__).parent))

# Simuler un upload
print("🔍 Test de l'extraction avec un fichier existant...")

# Chercher un fichier CV
upload_dir = Path("uploads/cvs")
if not upload_dir.exists():
    upload_dir = Path("../uploads/cvs")

if upload_dir.exists():
    pdf_files = list(upload_dir.glob("*.pdf"))
    if pdf_files:
        test_file = pdf_files[0]
        print(f"📁 Fichier de test: {test_file.absolute()}")
        
        # Importer l'extracteur
        from app.services.cv_extractor_v3 import extractor_v3
        
        try:
            # Tester l'extraction
            result = extractor_v3.extract_from_file(str(test_file.absolute()))
            
            print(f"\n✅ Extraction réussie!")
            print(f"📋 Résultat:")
            print(f"   - nom: {result.get('nom', 'N/A')}")
            print(f"   - email: {result.get('email', 'N/A')}")
            print(f"   - telephone: {result.get('telephone', 'N/A')}")
            print(f"   - ville: {result.get('ville', 'N/A')}")
            print(f"   - competences_extraites: {len(result.get('competences_extraites', []))}")
            
            # Tester l'extraction du texte
            import pdfplumber
            with pdfplumber.open(str(test_file.absolute())) as pdf:
                text = '\n'.join([page.extract_text() or "" for page in pdf.pages])
                print(f"   - texte (simple): {len(text)} caractères")
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"⚠️ Aucun fichier PDF trouvé")
else:
    print(f"❌ Répertoire uploads/cvs n'existe pas")

