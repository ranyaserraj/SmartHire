"""Simulation complète d'un upload pour tester l'extraction"""
import sys
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).parent))

# Simuler le processus d'upload
print("=" * 60)
print("SIMULATION COMPLÈTE DE L'UPLOAD")
print("=" * 60)

# 1. Trouver un fichier CV
upload_dir = Path("uploads/cvs")
if not upload_dir.exists():
    upload_dir = Path("../uploads/cvs")

pdf_files = list(upload_dir.glob("*.pdf"))
if not pdf_files:
    print("❌ Aucun fichier PDF trouvé pour le test")
    sys.exit(1)

test_file = pdf_files[0]
print(f"\n📁 Fichier de test: {test_file.absolute()}")

# 2. Simuler le processus d'upload
print("\n🔄 Simulation du processus d'upload...")

# Simuler les variables comme dans l'endpoint
file_path_str = str(test_file.absolute())
file_type = 'pdf'

# Initialiser les variables comme dans l'endpoint
nom_complet = ""
email = ""
telephone = ""
ville = ""
competences = []
experience = []
formation = []
langues = []
contenu_texte = ""

# 3. Appeler l'extraction (comme dans l'endpoint)
print("\n🔍 Étape 1: Extraction des données...")
try:
    from app.services.cv_extractor_v3 import extractor_v3
    
    print(f"   Appel: extractor_v3.extract_from_file('{file_path_str}')")
    extracted_result = extractor_v3.extract_from_file(file_path_str)
    print(f"   ✅ Extraction terminée")
    print(f"   Type: {type(extracted_result)}")
    print(f"   Clés: {list(extracted_result.keys())}")
    
    # Extraire les données
    nom_complet = extracted_result.get("nom", "") or ""
    email = extracted_result.get("email", "") or ""
    telephone = extracted_result.get("telephone", "") or ""
    ville = extracted_result.get("ville", "") or ""
    competences = extracted_result.get("competences_extraites", []) or []
    
    print(f"\n📊 Données extraites:")
    print(f"   - Nom: '{nom_complet}'")
    print(f"   - Email: '{email}'")
    print(f"   - Téléphone: '{telephone}'")
    print(f"   - Ville: '{ville}'")
    print(f"   - Compétences: {len(competences)}")
    
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    import traceback
    traceback.print_exc()

# 4. Extraire le texte (comme dans l'endpoint)
print("\n🔍 Étape 2: Extraction du texte...")
try:
    import pdfplumber
    from collections import defaultdict
    
    text_blocks = []
    with pdfplumber.open(file_path_str) as pdf:
        for page in pdf.pages:
            words = page.extract_words(
                x_tolerance=3,
                y_tolerance=3,
                keep_blank_chars=False
            )
            
            if words:
                lines_dict = defaultdict(list)
                for word in words:
                    y_coord = round(word['top'])
                    lines_dict[y_coord].append((word['x0'], word['text']))
                
                for y in sorted(lines_dict.keys()):
                    line_words = sorted(lines_dict[y], key=lambda x: x[0])
                    line_text = ' '.join([w[1] for w in line_words])
                    text_blocks.append(line_text)
            else:
                page_text = page.extract_text()
                if page_text:
                    text_blocks.append(page_text)
    
    contenu_texte = '\n'.join(text_blocks)
    print(f"   ✅ Texte extrait: {len(contenu_texte)} caractères")
    
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    import traceback
    traceback.print_exc()

# 5. Vérifier les résultats finaux
print("\n📋 Résultats finaux:")
print(f"   - Nom complet: '{nom_complet}' (vide: {not nom_complet})")
print(f"   - Email: '{email}' (vide: {not email})")
print(f"   - Téléphone: '{telephone}' (vide: {not telephone})")
print(f"   - Ville: '{ville}' (vide: {not ville})")
print(f"   - Compétences: {len(competences)} (vide: {len(competences) == 0})")
print(f"   - Contenu texte: {len(contenu_texte)} caractères (vide: {not contenu_texte})")

if not nom_complet and not email and not telephone and not ville and not contenu_texte:
    print("\n❌ PROBLÈME: Toutes les données sont vides!")
else:
    print("\n✅ Au moins une donnée a été extraite")

print("\n" + "=" * 60)

