"""Test complet du flux de l'endpoint upload_cv"""
import sys
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("TEST COMPLET DU FLUX ENDPOINT UPLOAD_CV")
print("=" * 60)

# Simuler exactement ce qui se passe dans l'endpoint
upload_dir = Path("uploads/cvs")
if not upload_dir.exists():
    upload_dir = Path("../uploads/cvs")

pdf_files = list(upload_dir.glob("*.pdf"))
if not pdf_files:
    print("❌ Aucun fichier PDF trouvé")
    sys.exit(1)

test_file = pdf_files[0]
file_path_str = str(test_file.absolute())

print(f"\n📁 Fichier de test: {file_path_str}")
print(f"📊 Taille: {os.path.getsize(file_path_str)} bytes")
print(f"✅ Existe: {os.path.exists(file_path_str)}")

# Simuler les variables comme dans l'endpoint
nom_complet = ""
email = ""
telephone = ""
ville = ""
competences = []
experience = []
formation = []
langues = []
contenu_texte = ""

print(f"\n🔍 ÉTAPE 2: Extraction des données du CV")
try:
    print(f"   Vérification du fichier: {file_path_str}")
    if not os.path.exists(file_path_str):
        raise FileNotFoundError(f"Le fichier n'existe pas: {file_path_str}")
    file_size_check = os.path.getsize(file_path_str)
    print(f"   ✅ Fichier trouvé, taille: {file_size_check} bytes")
    
    if file_size_check == 0:
        raise ValueError("Le fichier est vide (0 bytes)")
    
    # Appeler l'extraction
    print(f"   🔄 Appel de extractor_v3.extract_from_file({file_path_str})...")
    print(f"   📍 Chemin absolu: {os.path.abspath(file_path_str)}")
    print(f"   📍 Fichier existe: {os.path.exists(file_path_str)}")
    
    from app.services.cv_extractor_v3 import extractor_v3
    
    try:
        extracted_result = extractor_v3.extract_from_file(file_path_str)
    except Exception as extract_error:
        print(f"   ❌ ERREUR lors de l'appel extract_from_file: {extract_error}")
        import traceback
        traceback.print_exc()
        raise
    
    print(f"   ✅ Extraction terminée. Type de résultat: {type(extracted_result)}")
    print(f"   📋 Clés du résultat: {list(extracted_result.keys()) if isinstance(extracted_result, dict) else 'N/A'}")
    
    if not extracted_result:
        raise ValueError(f"L'extraction a retourné un résultat vide: {extracted_result}")
    if not isinstance(extracted_result, dict):
        raise ValueError(f"L'extraction a retourné un type invalide: {type(extracted_result)}, valeur: {extracted_result}")
    
    print(f"🔍 Contenu complet du résultat d'extraction:")
    for key, value in extracted_result.items():
        if isinstance(value, list):
            print(f"   - {key}: {len(value)} éléments")
        else:
            print(f"   - {key}: {value}")
    
    # Extraire les données du résultat
    nom_complet = extracted_result.get("nom", "") or ""
    email = extracted_result.get("email", "") or ""
    telephone = extracted_result.get("telephone", "") or ""
    ville = extracted_result.get("ville", "") or ""
    competences = extracted_result.get("competences_extraites", []) or []
    
    # Nettoyer les chaînes
    nom_complet = nom_complet.strip() if nom_complet else ""
    email = email.strip() if email else ""
    telephone = telephone.strip() if telephone else ""
    ville = ville.strip() if ville else ""
    
    print(f"\n🧹 Données nettoyées:")
    print(f"   - Nom complet: '{nom_complet}' (longueur: {len(nom_complet)})")
    print(f"   - Email: '{email}' (longueur: {len(email)})")
    print(f"   - Téléphone: '{telephone}' (longueur: {len(telephone)})")
    print(f"   - Ville: '{ville}' (longueur: {len(ville)})")
    print(f"   - Compétences: {len(competences)}")
    
    # Convertir les chaînes vides en None pour la base de données
    nom_complet_db = nom_complet if nom_complet else None
    email_db = email if email else None
    telephone_db = telephone if telephone else None
    ville_db = ville if ville else None
    competences_db = competences if competences else None
    
    print(f"\n📝 Valeurs pour la base de données:")
    print(f"   - nom_complet_db: {nom_complet_db}")
    print(f"   - email_db: {email_db}")
    print(f"   - telephone_db: {telephone_db}")
    print(f"   - ville_db: {ville_db}")
    print(f"   - competences_db: {len(competences_db) if competences_db else 0} compétences")
    
    # Vérification finale
    if not nom_complet_db and not email_db and not telephone_db and not ville_db:
        print(f"\n❌ PROBLÈME: Toutes les données sont None!")
    else:
        print(f"\n✅ Données extraites avec succès!")
        
except Exception as e:
    print(f"\n❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)

