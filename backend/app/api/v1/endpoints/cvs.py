from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.cv import CV
from app.schemas.cv import CVResponse, CVUpdateData, CVExtractedData, CVUploadResponse
from app.core.deps import get_current_user
from app.services.cv_extractor_v3 import extractor_v3
import shutil
import os
import sys
from datetime import datetime
from pathlib import Path
from collections import defaultdict
import pdfplumber
import logging

# Configurer le logging pour voir les messages dans uvicorn
logger = logging.getLogger(__name__)

router = APIRouter()

# Utiliser un chemin absolu basé sur le répertoire du projet backend
# Le serveur est lancé depuis backend/, donc on utilise le répertoire courant
# ou on remonte depuis le fichier jusqu'à trouver le répertoire backend/
current_file = Path(__file__).resolve()
# Chercher le répertoire backend/ (celui qui contient app/ et uploads/)
BASE_DIR = current_file.parent
while BASE_DIR != BASE_DIR.parent:
    if (BASE_DIR / "app").exists() and (BASE_DIR / "app" / "main.py").exists():
        break
    BASE_DIR = BASE_DIR.parent
else:
    # Fallback: utiliser le répertoire courant
    BASE_DIR = Path.cwd()

UPLOAD_DIR = BASE_DIR / "uploads" / "cvs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
print(f"📁 Répertoire d'upload configuré: {UPLOAD_DIR.absolute()}")

@router.post("/upload", response_model=CVUploadResponse)
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"\n{'='*60}")
    logger.info(f"📤 NOUVEL UPLOAD DE CV")
    logger.info(f"{'='*60}")
    logger.info(f"👤 Utilisateur: {current_user.email} (ID: {current_user.id})")
    logger.info(f"📄 Fichier: {file.filename}")
    logger.info(f"📏 Taille: {file.size if hasattr(file, 'size') else 'N/A'} bytes")
    logger.info(f"📋 Content-Type: {file.content_type}")
    # Aussi utiliser print pour la console
    print(f"\n{'='*60}")
    print(f"📤 NOUVEL UPLOAD DE CV")
    print(f"{'='*60}")
    print(f"👤 Utilisateur: {current_user.email} (ID: {current_user.id})")
    print(f"📄 Fichier: {file.filename}")
    print(f"📏 Taille: {file.size if hasattr(file, 'size') else 'N/A'} bytes")
    print(f"📋 Content-Type: {file.content_type}")
    
    # Sauvegarder le fichier
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    original_filename = file.filename or "cv_upload.pdf"
    filename = f"{current_user.id}_{timestamp}_{original_filename}"
    file_path = UPLOAD_DIR / filename
    file_path_str = str(file_path)
    
    print(f"\n📁 ÉTAPE 1: Sauvegarde du fichier")
    print(f"   Chemin: {file_path_str}")
    print(f"   Répertoire parent existe: {file_path.parent.exists()}")
    
    # S'assurer que le répertoire existe
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Sauvegarder le fichier - IMPORTANT: lire le contenu avant
    print(f"   Lecture du contenu du fichier...")
    try:
        file_content = await file.read()
        print(f"   ✅ Contenu lu: {len(file_content)} bytes")
    except Exception as e:
        print(f"   ❌ ERREUR lors de la lecture du fichier: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erreur lors de la lecture du fichier: {str(e)}")
    
    if len(file_content) == 0:
        raise HTTPException(status_code=400, detail="Le fichier uploadé est vide")
    
    # Écrire le fichier
    print(f"   Écriture du fichier sur le disque...")
    try:
        with open(file_path_str, "wb") as buffer:
            buffer.write(file_content)
        print(f"   ✅ Fichier écrit sur le disque")
    except Exception as e:
        print(f"   ❌ ERREUR lors de l'écriture du fichier: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'écriture du fichier: {str(e)}")
    
    # Vérifier que le fichier est bien écrit
    if not os.path.exists(file_path_str):
        raise HTTPException(status_code=500, detail="Le fichier n'a pas pu être sauvegardé")
    
    file_size = os.path.getsize(file_path_str)
    print(f"   ✅ Fichier sauvegardé: {file_size} bytes")
    
    if file_size == 0:
        raise HTTPException(status_code=400, detail="Le fichier uploadé est vide")
    
    if file_size != len(file_content):
        print(f"   ⚠️ ATTENTION: Taille différente! Sauvegardé: {file_size}, Original: {len(file_content)}")
    
    # Vérifier que le fichier est un PDF valide (magic bytes)
    if file_size >= 4:
        with open(file_path_str, "rb") as f:
            magic_bytes = f.read(4)
            if magic_bytes[:4] != b'%PDF':
                print(f"   ⚠️ ATTENTION: Le fichier ne semble pas être un PDF valide (magic bytes: {magic_bytes})")
            else:
                print(f"   ✅ Fichier PDF valide confirmé")
    
    # Déterminer le type de fichier
    file_extension = os.path.splitext(original_filename)[1].lower().lstrip('.')
    file_type = file_extension if file_extension in ['pdf', 'doc', 'docx'] else 'pdf'
    print(f"   Type de fichier détecté: {file_type}")
    
    # Extraire les données du CV
    # Initialiser les variables avant le try pour qu'elles soient accessibles après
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
        # Vérifier que le fichier existe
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
        
        # Vérifier d'abord si on peut lire le texte du PDF
        print(f"   🔍 Vérification du texte extrait du PDF...")
        try:
            with pdfplumber.open(file_path_str) as pdf:
                test_text = '\n'.join([page.extract_text() or "" for page in pdf.pages])
                print(f"   📄 Texte extrait du PDF: {len(test_text)} caractères")
                if len(test_text) > 0:
                    print(f"   📝 Aperçu (premiers 200 caractères): {repr(test_text[:200])}")
                else:
                    print(f"   ⚠️ ATTENTION: Le PDF ne contient pas de texte extractible (peut-être scanné/image)")
        except Exception as e:
            print(f"   ⚠️ Erreur lors de la lecture du PDF: {e}")
        sys.stdout.flush()
        
        # FORCER l'extraction - ne pas laisser passer d'erreur silencieuse
        print(f"   🔄 AVANT l'appel extract_from_file...")
        sys.stdout.flush()  # Forcer l'affichage
        
        try:
            extracted_result = extractor_v3.extract_from_file(file_path_str)
            print(f"   ✅ APRÈS l'appel extract_from_file - SUCCÈS")
            sys.stdout.flush()
        except Exception as extract_error:
            print(f"   ❌❌❌ ERREUR CRITIQUE lors de l'appel extract_from_file: {extract_error}")
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
            raise  # Re-lancer l'erreur pour qu'elle soit capturée par le bloc except principal
        
        print(f"   ✅ Extraction terminée. Type de résultat: {type(extracted_result)}")
        print(f"   📋 Clés du résultat: {list(extracted_result.keys()) if isinstance(extracted_result, dict) else 'N/A'}")
        sys.stdout.flush()
        
        # Vérifier que le résultat n'est pas vide
        if not extracted_result:
            raise ValueError(f"L'extraction a retourné un résultat vide: {extracted_result}")
        if not isinstance(extracted_result, dict):
            raise ValueError(f"L'extraction a retourné un type invalide: {type(extracted_result)}, valeur: {extracted_result}")
        
        # Afficher le contenu complet du résultat pour debug
        print(f"🔍 Contenu complet du résultat d'extraction:")
        for key, value in extracted_result.items():
            if isinstance(value, list):
                print(f"   - {key}: {len(value)} éléments")
                if len(value) > 0 and len(value) <= 5:
                    print(f"     → {value}")
            else:
                print(f"   - {key}: {repr(value)}")
        sys.stdout.flush()
        
        # Extraire les données du résultat
        # Utiliser .get() avec valeur par défaut pour éviter None
        print(f"\n📥 Extraction des valeurs du résultat...")
        nom_complet = extracted_result.get("nom", "") or ""
        email = extracted_result.get("email", "") or ""
        telephone = extracted_result.get("telephone", "") or ""
        ville = extracted_result.get("ville", "") or ""
        competences = extracted_result.get("competences_extraites", []) or []
        experience = extracted_result.get("experience", []) or []
        formation = extracted_result.get("formation", []) or []
        langues = extracted_result.get("langues", []) or []
        
        print(f"   📋 Valeurs extraites AVANT nettoyage:")
        print(f"      - nom_complet: {repr(nom_complet)}")
        print(f"      - email: {repr(email)}")
        print(f"      - telephone: {repr(telephone)}")
        print(f"      - ville: {repr(ville)}")
        print(f"      - competences: {len(competences)} éléments")
        sys.stdout.flush()
        
        # S'assurer que les listes sont bien des listes et non None
        if competences is None:
            competences = []
        if not isinstance(competences, list):
            competences = []
        if experience is None:
            experience = []
        if not isinstance(experience, list):
            experience = []
        if formation is None:
            formation = []
        if not isinstance(formation, list):
            formation = []
        if langues is None:
            langues = []
        if not isinstance(langues, list):
            langues = []
        
        # Nettoyer les chaînes (enlever les espaces en début/fin)
        nom_complet = nom_complet.strip() if nom_complet else ""
        email = email.strip() if email else ""
        telephone = telephone.strip() if telephone else ""
        ville = ville.strip() if ville else ""
        
        print(f"\n🧹 Données nettoyées APRÈS strip():")
        print(f"   - Nom complet: {repr(nom_complet)} (longueur: {len(nom_complet)}, vide: {not nom_complet})")
        print(f"   - Email: {repr(email)} (longueur: {len(email)}, vide: {not email})")
        print(f"   - Téléphone: {repr(telephone)} (longueur: {len(telephone)}, vide: {not telephone})")
        print(f"   - Ville: {repr(ville)} (longueur: {len(ville)}, vide: {not ville})")
        print(f"   - Compétences: {len(competences)} (vide: {len(competences) == 0})")
        sys.stdout.flush()
        
        print(f"📊 Données extraites:")
        print(f"   - Nom: {nom_complet}")
        print(f"   - Email: {email}")
        print(f"   - Téléphone: {telephone}")
        print(f"   - Ville: {ville}")
        print(f"   - Compétences: {len(competences)} trouvées")
        print(f"   - Expériences: {len(experience)} trouvées")
        print(f"   - Formations: {len(formation)} trouvées")
        print(f"   - Langues: {len(langues)} trouvées")
        
        # Récupérer le contenu texte complet du CV
        # Utiliser la même méthode que l'extracteur pour extraire le texte
        contenu_texte = ""
        try:
            if file_type == 'pdf':
                print(f"📄 Extraction du texte complet du PDF...")
                text_blocks = []
                with pdfplumber.open(file_path_str) as pdf:
                    for page in pdf.pages:
                        try:
                            # Utiliser la même méthode que l'extracteur (extraction spatiale)
                            words = page.extract_words(
                                x_tolerance=3,
                                y_tolerance=3,
                                keep_blank_chars=False
                            )
                            
                            if words:
                                # Regrouper par lignes (même coordonnée y)
                                lines_dict = defaultdict(list)
                                
                                for word in words:
                                    y_coord = round(word['top'])
                                    lines_dict[y_coord].append((word['x0'], word['text']))
                                
                                # Trier les lignes de haut en bas
                                for y in sorted(lines_dict.keys()):
                                    # Trier les mots de gauche à droite
                                    line_words = sorted(lines_dict[y], key=lambda x: x[0])
                                    line_text = ' '.join([w[1] for w in line_words])
                                    text_blocks.append(line_text)
                            else:
                                # Fallback: extraction simple
                                page_text = page.extract_text()
                                if page_text:
                                    text_blocks.append(page_text)
                        except Exception as e:
                            print(f"⚠️ Erreur extraction page {page.page_number}: {e}")
                            # Fallback: extraction simple
                            page_text = page.extract_text()
                            if page_text:
                                text_blocks.append(page_text)
                
                contenu_texte = '\n'.join(text_blocks)
                print(f"✅ Texte extrait: {len(contenu_texte)} caractères")
            else:
                # Pour les autres formats, on peut essayer de lire le texte
                # Pour l'instant, on laisse vide pour les formats non-PDF
                pass
        except Exception as e:
            print(f"⚠️ Erreur lors de la lecture du texte: {e}")
            import traceback
            traceback.print_exc()
            contenu_texte = ""
    except Exception as e:
        # En cas d'erreur d'extraction, utiliser des valeurs par défaut
        import traceback
        print(f"\n{'='*60}")
        print(f"❌❌❌ ERREUR CRITIQUE lors de l'extraction du CV ❌❌❌")
        print(f"{'='*60}")
        print(f"Erreur: {e}")
        print(f"Type d'erreur: {type(e).__name__}")
        print(f"📋 Traceback complet:")
        traceback.print_exc()
        print(f"⚠️ Utilisation de valeurs par défaut vides")
        print(f"{'='*60}\n")
        sys.stdout.flush()  # Forcer l'affichage
        
        nom_complet = ""
        email = ""
        telephone = ""
        ville = ""
        competences = []
        experience = []
        formation = []
        langues = []
        contenu_texte = ""
        
        # Essayer quand même de lire le texte du PDF même si l'extraction a échoué
        try:
            if file_type == 'pdf' and os.path.exists(file_path_str):
                print(f"🔄 Tentative d'extraction simple du texte après erreur...")
                with pdfplumber.open(file_path_str) as pdf:
                    text_pages = []
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_pages.append(page_text)
                    contenu_texte = '\n'.join(text_pages)
                    print(f"✅ Texte extrait (fallback): {len(contenu_texte)} caractères")
        except Exception as e2:
            print(f"⚠️ Impossible de lire le texte du PDF: {e2}")
            import traceback
            traceback.print_exc()
            contenu_texte = ""
    
    # Créer l'entrée dans la base de données avec les données extraites
    print(f"💾 Sauvegarde dans la base de données:")
    print(f"   - Nom complet: '{nom_complet}' (vide: {not nom_complet})")
    print(f"   - Email: '{email}' (vide: {not email})")
    print(f"   - Téléphone: '{telephone}' (vide: {not telephone})")
    print(f"   - Ville: '{ville}' (vide: {not ville})")
    print(f"   - Compétences: {len(competences)} (vide: {len(competences) == 0})")
    
    # Convertir les chaînes vides en None pour la base de données
    nom_complet_db = nom_complet if nom_complet else None
    email_db = email if email else None
    telephone_db = telephone if telephone else None
    ville_db = ville if ville else None
    competences_db = competences if competences else None
    
    print(f"📝 Valeurs pour la base de données:")
    print(f"   - nom_complet_db: {nom_complet_db}")
    print(f"   - email_db: {email_db}")
    print(f"   - telephone_db: {telephone_db}")
    print(f"   - ville_db: {ville_db}")
    print(f"   - competences_db: {len(competences_db) if competences_db else 0} compétences")
    print(f"   - contenu_texte: {len(contenu_texte)} caractères (vide: {not contenu_texte})")
    
    # Sauvegarder le chemin relatif pour servir via HTTP
    relative_path = f"/uploads/cvs/{filename}"
    
    new_cv = CV(
        user_id=current_user.id,
        nom_fichier=original_filename,
        type_fichier=file_type,
        chemin_fichier=relative_path,
        nom_complet=nom_complet_db,
        email_cv=email_db,
        telephone_cv=telephone_db,
        ville=ville_db,
        competences_extraites=competences_db,
        contenu_texte=contenu_texte if contenu_texte else ""
    )
    try:
        db.add(new_cv)
        db.commit()
        db.refresh(new_cv)
        print(f"✅ CV sauvegardé avec ID: {new_cv.id}")
    except Exception as e:
        print(f"❌ ERREUR lors de la sauvegarde en base de données: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur lors de la sauvegarde: {str(e)}")
    
    print(f"📋 Vérification après sauvegarde en base de données:")
    print(f"   - Nom complet: {repr(new_cv.nom_complet)}")
    print(f"   - Email: {repr(new_cv.email_cv)}")
    print(f"   - Téléphone: {repr(new_cv.telephone_cv)}")
    print(f"   - Ville: {repr(new_cv.ville)}")
    print(f"   - Compétences: {len(new_cv.competences_extraites) if new_cv.competences_extraites else 0} compétences")
    print(f"   - Contenu texte: {len(new_cv.contenu_texte) if new_cv.contenu_texte else 0} caractères")
    
    # Vérification critique
    if not new_cv.nom_complet and not new_cv.email_cv and not new_cv.telephone_cv and not new_cv.ville and not new_cv.contenu_texte:
        print(f"⚠️⚠️⚠️ ATTENTION CRITIQUE: Toutes les données extraites sont null/vides!")
        print(f"   Cela indique que l'extraction n'a PAS fonctionné.")
        print(f"   Vérifiez les logs ci-dessus pour voir où l'extraction a échoué.")
    else:
        print(f"✅ Au moins une donnée a été extraite avec succès")
    
    # Vérifier que les données ne sont pas toutes null
    if not new_cv.nom_complet and not new_cv.email_cv and not new_cv.telephone_cv and not new_cv.ville:
        print(f"⚠️ ATTENTION: Toutes les données extraites sont null/vides!")
        print(f"   Cela peut indiquer que l'extraction n'a pas fonctionné correctement.")
    else:
        print(f"✅ Au moins une donnée a été extraite avec succès")
    
    # Construire extracted_data pour le frontend
    # S'assurer que les listes ne sont pas None
    competences_list = competences if competences else []
    experience_list = experience if experience else []
    formation_list = formation if formation else []
    langues_list = langues if langues else []
    
    extracted_data = CVExtractedData(
        nom_complet=nom_complet if nom_complet else None,
        email=email if email else None,
        telephone=telephone if telephone else None,
        ville=ville if ville else None,
        competences=competences_list,
        experience=experience_list,
        formation=formation_list,
        langues=langues_list,
        contenu_texte=contenu_texte if contenu_texte else ""
    )
    
    print(f"📤 Données envoyées au frontend:")
    print(f"   - Nom complet: {extracted_data.nom_complet}")
    print(f"   - Email: {extracted_data.email}")
    print(f"   - Téléphone: {extracted_data.telephone}")
    print(f"   - Ville: {extracted_data.ville}")
    print(f"   - Compétences: {len(extracted_data.competences)}")
    
    # Retourner un objet avec id et extracted_data pour le frontend
    return CVUploadResponse(
        id=new_cv.id,
        extracted_data=extracted_data
    )

@router.get("/", response_model=List[CVResponse])
def get_user_cvs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cvs = db.query(CV).filter(CV.user_id == current_user.id).all()
    return cvs

@router.get("/{cv_id}", response_model=CVResponse)
def get_cv(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cv = db.query(CV).filter(CV.id == cv_id, CV.user_id == current_user.id).first()
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    return cv

@router.put("/{cv_id}/update-data", response_model=CVResponse)
def update_cv_data(
    cv_id: int,
    cv_data: CVUpdateData,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mettre à jour les données extraites du CV après vérification"""
    cv = db.query(CV).filter(CV.id == cv_id, CV.user_id == current_user.id).first()
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    
    # Mettre à jour les champs si fournis (ignorer cv_id du schéma car il vient de l'URL)
    if cv_data.nom_complet is not None:
        cv.nom_complet = cv_data.nom_complet
    if cv_data.email_cv is not None:
        cv.email_cv = cv_data.email_cv
    if cv_data.telephone_cv is not None:
        cv.telephone_cv = cv_data.telephone_cv
    if cv_data.ville is not None:
        cv.ville = cv_data.ville
    if cv_data.competences_extraites:
        cv.competences_extraites = cv_data.competences_extraites
    
    db.commit()
    db.refresh(cv)
    
    return cv

@router.delete("/{cv_id}")
def delete_cv(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cv = db.query(CV).filter(CV.id == cv_id, CV.user_id == current_user.id).first()
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    
    # Supprimer le fichier
    if cv.chemin_fichier and os.path.exists(cv.chemin_fichier):
        try:
            os.remove(cv.chemin_fichier)
        except Exception as e:
            print(f"⚠️ Erreur lors de la suppression du fichier: {e}")
    
    db.delete(cv)
    db.commit()
    
    return {"message": "CV deleted successfully"}


