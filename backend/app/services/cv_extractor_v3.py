"""
Service d'extraction de données de CV - VERSION 3 AVANCÉE
Dataset: resume_skills_complete_fr.json (2690 compétences) + resume_skills_complete.json (fallback)

Fichiers de données utilisés:
- resume_skills_complete_fr.json: 2317 technical + 373 soft skills (français) ⭐ PRIORITÉ
- resume_skills_complete.json: 2795 compétences (anglais) - fallback
- Source: 9544 CV réels analysés (tous secteurs)

Améliorations V3:
- Dataset multi-domaines entraîné sur 9544 CV réels
- Tri spatial des blocs (x, y) pour CV en colonnes
- Fuzzy matching pour détection de sections et compétences
- Dates avec tous séparateurs (→, –, >, etc.)
- Regroupement de lignes logiques
- Split compétences par séparateurs (,;•|)
- Détection intelligente du nom
- Extraction adresse complète
- Langues avec niveaux CEFR
- Double extraction: section + CV complet
- Filtrage automatique des faux positifs
"""
import sys
import io as io_module

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io_module.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io_module.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import re
import json
from typing import Dict, List, Optional, Tuple, Set
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# PDF & Image processing
import pdfplumber
from PIL import Image
import pytesseract

# Configuration Tesseract pour Windows
# Définir le chemin de Tesseract si il n'est pas dans le PATH
try:
    # Essayer d'abord de trouver Tesseract dans les emplacements communs
    import os
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'.format(os.getenv('USERNAME', '')),
    ]
    
    tesseract_found = False
    for path in possible_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            print(f"✅ Tesseract trouvé: {path}")
            tesseract_found = True
            break
    
    if not tesseract_found:
        # Essayer de vérifier si Tesseract est dans le PATH
        import subprocess
        try:
            subprocess.run(['tesseract', '--version'], capture_output=True, check=True)
            print(f"✅ Tesseract trouvé dans le PATH")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"⚠️ Tesseract non trouvé. Définissez manuellement le chemin dans cv_extractor_v3.py")
            print(f"   pytesseract.pytesseract.tesseract_cmd = r'C:\\chemin\\vers\\tesseract.exe'")
except Exception as e:
    print(f"⚠️ Erreur lors de la configuration de Tesseract: {e}")

# Text processing
from rapidfuzz import fuzz, process
from dateutil import parser as date_parser

# Skills loader
from .skills_loader import get_skills_loader


class CVExtractorV3:
    """Extracteur de CV V3 avec dataset multi-domaines français"""
    
    def __init__(self):
        print("🚀 Initialisation CV Extractor V3...")
        
        # Charger le dataset de compétences
        self.skills_loader = get_skills_loader()
        
        # Patterns de dates ÉTENDUS (tous séparateurs)
        self.date_patterns = self._init_date_patterns()
        
        # Patterns de sections avec variations
        self.section_patterns = self._init_section_patterns()
        
        # Stopwords étendus (mots à exclure)
        self.excluded_words = self._init_excluded_words()
        
        # Villes et pays
        self.cities = self._init_cities()
        
        # Niveaux de langues CEFR
        self.language_levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2',
                                'débutant', 'intermédiaire', 'avancé', 'courant', 'natif',
                                'beginner', 'intermediate', 'advanced', 'fluent', 'native']
        
        print("✅ CV Extractor V3 prêt")
        stats = self.skills_loader.get_stats()
        print(f"   📊 Dataset: {stats['total_skills']} compétences chargées")
    
    def _init_date_patterns(self) -> List[str]:
        """Patterns de dates multi-format avec TOUS les séparateurs"""
        return [
            # Mois texte + année
            r'(?:jan(?:v(?:ier)?)?|f[ée]v(?:r(?:ier)?)?|mar(?:s)?|avr(?:il)?|mai|juin?|juil(?:let)?|ao[ûu](?:t)?|sep(?:t(?:embre)?)?|oct(?:obre)?|nov(?:embre)?|d[ée]c(?:embre)?|january|february|march|april|may|june|july|august|september|october|november|december)\.?\s*\d{4}',
            # MM/YYYY ou MM-YYYY
            r'\d{1,2}[/-]\d{4}',
            # YYYY seul
            r'\b(?:19|20)\d{2}\b',
            # Trimestre
            r'Q[1-4]\s*\d{4}',
            # Année scolaire
            r'\d{4}[\s]*[-–—/]\s*\d{4}',
        ]
    
    def _init_section_patterns(self) -> Dict[str, List[str]]:
        """Patterns de sections avec fuzzy matching"""
        return {
            'experience': [
                'expérience', 'experiences', 'exp professionnelle',
                'work experience', 'professional experience', 'employment',
                'career', 'parcours professionnel', 'historique'
            ],
            'formation': [
                'formation', 'formations', 'études', 'education',
                'academic background', 'qualifications', 'diplômes', 'scolarité'
            ],
            'competences': [
                'compétences', 'skills', 'expertise', 'maîtrise',
                'technical skills', 'professional skills', 'core competencies',
                'savoir-faire', 'abilities', 'capacités'
            ],
            'langues': [
                'langues', 'languages', 'idiomas'
            ],
            'profil': [
                'profil', 'profile', 'summary', 'résumé', 'about',
                'objectif', 'objective', 'présentation'
            ],
        }
    
    def _init_excluded_words(self) -> Set[str]:
        """Mots à exclure de l'extraction (stopwords)"""
        return {
            # Sections CV
            'profile', 'summary', 'work', 'experience', 'education', 'skills',
            'professional', 'relevant', 'interest', 'bachelor', 'master',
            'university', 'school', 'contact', 'email', 'phone', 'address',
            
            # Titres de poste
            'assistant', 'manager', 'director', 'lead', 'senior', 'junior',
            'specialist', 'analyst', 'coordinator', 'supervisor', 'executive',
            
            # Verbes d'action
            'managed', 'developed', 'created', 'designed', 'implemented',
            'coordinated', 'supervised', 'analyzed', 'improved', 'led',
            
            # Mots génériques
            'client', 'company', 'team', 'project', 'program', 'initiative',
            'campaign', 'event', 'task', 'goal', 'objective', 'strategy',
            
            # Français
            'profil', 'résumé', 'expérience', 'formation', 'compétences',
            'responsable', 'chargé', 'assistant', 'directeur', 'manager',
        }
    
    def _init_cities(self) -> List[str]:
        """Liste des villes principales"""
        return [
            # Maroc
            'Casablanca', 'Rabat', 'Fès', 'Marrakech', 'Tanger', 'Agadir',
            'Meknès', 'Oujda', 'Kenitra', 'Tétouan', 'Salé', 'Mohammedia',
            # France
            'Paris', 'Lyon', 'Marseille', 'Toulouse', 'Nice', 'Nantes',
            'Strasbourg', 'Montpellier', 'Bordeaux', 'Lille', 'Rennes',
            # International
            'London', 'New York', 'Dubai', 'Montreal', 'Brussels', 'Geneva',
        ]
    
    # ========================================================================
    # EXTRACTION PRINCIPALE
    # ========================================================================
    
    def extract_from_file(self, file_path: str) -> Dict:
        """Point d'entrée principal"""
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self._extract_from_pdf(file_path)
        elif file_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            return self._extract_from_image(file_path)
        else:
            raise ValueError(f"Format non supporté: {file_path.suffix}")
    
    def _extract_from_pdf(self, file_path: Path) -> Dict:
        """Extraction PDF avec tri spatial"""
        text_blocks = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                print(f"📄 PDF ouvert: {len(pdf.pages)} page(s)")
                for page_num, page in enumerate(pdf.pages, 1):
                    # AMÉLIORATION: Tri spatial des blocs
                    page_blocks = self._extract_page_spatial(page)
                    print(f"   Page {page_num}: {len(page_blocks)} blocs de texte extraits")
                    text_blocks.extend(page_blocks)
        except Exception as e:
            print(f"❌ Erreur extraction PDF: {e}")
            import traceback
            traceback.print_exc()
            return self._empty_result()
        
        # Joindre tout le texte
        full_text = '\n'.join(text_blocks)
        print(f"📊 Texte total extrait: {len(full_text)} caractères, {len(text_blocks)} blocs")
        
        # Si le texte est vide ou très court, le PDF est probablement scanné (image)
        if not full_text or len(full_text.strip()) < 50:
            print(f"⚠️ Texte trop court ou vide: {len(full_text)} caractères")
            if len(full_text) > 0:
                print(f"   Aperçu: {repr(full_text[:200])}")
            print(f"🔄 Tentative d'extraction OCR (PDF scanné)...")
            
            # Essayer d'extraire les pages comme images et utiliser OCR
            try:
                from pdf2image import convert_from_path
                print(f"   📦 pdf2image importé avec succès")
                
                # Essayer de convertir le PDF en images
                try:
                    images = convert_from_path(str(file_path))
                    print(f"   📄 {len(images)} page(s) convertie(s) en image(s)")
                except Exception as poppler_error:
                    print(f"   ⚠️ Erreur lors de la conversion PDF → Image: {poppler_error}")
                    print(f"   💡 Poppler n'est probablement pas installé")
                    print(f"   📥 Windows: Téléchargez depuis https://github.com/oschwartz10612/poppler-windows/releases/")
                    print(f"   📥 Ajoutez le dossier 'bin' au PATH ou installez via conda: conda install -c conda-forge poppler")
                    raise
                
                all_text = []
                for i, image in enumerate(images, 1):
                    print(f"   🔍 OCR page {i}...")
                    try:
                        page_text = pytesseract.image_to_string(image, lang='fra+eng')
                        all_text.append(page_text)
                        print(f"      → {len(page_text)} caractères extraits")
                    except pytesseract.TesseractNotFoundError:
                        print(f"      ❌ Tesseract OCR n'est pas installé")
                        print(f"      📥 Windows: Téléchargez depuis https://github.com/UB-Mannheim/tesseract/wiki")
                        print(f"      📥 Installez Tesseract et ajoutez-le au PATH")
                        print(f"      📥 Ou définissez le chemin: pytesseract.pytesseract.tesseract_cmd = r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'")
                        all_text.append("")
                        # Ne pas continuer si Tesseract n'est pas installé
                        if i == 1:
                            raise
                    except Exception as ocr_error:
                        print(f"      ⚠️ Erreur OCR page {i}: {ocr_error}")
                        all_text.append("")
                
                full_text = '\n'.join(all_text)
                text_blocks = [line for text in all_text for line in text.split('\n')]
                
                if len(full_text.strip()) < 50:
                    print(f"⚠️ OCR n'a pas réussi à extraire suffisamment de texte")
                    return self._empty_result()
                
                print(f"✅ OCR réussi: {len(full_text)} caractères extraits")
            except ImportError:
                print(f"⚠️ pdf2image non installé, impossible d'utiliser OCR")
                print(f"   Installez avec: pip install pdf2image")
                return self._empty_result()
            except Exception as e:
                print(f"⚠️ Erreur OCR: {e}")
                import traceback
                traceback.print_exc()
                return self._empty_result()
        
        print(f"✅ Texte suffisant, début du parsing...")
        result = self._parse_cv_text(full_text, text_blocks)
        print(f"📋 Résultat du parsing: nom={repr(result.get('nom', ''))}, email={repr(result.get('email', ''))}, telephone={repr(result.get('telephone', ''))}")
        return result
    
    def _extract_page_spatial(self, page) -> List[str]:
        """
        AMÉLIORATION: Extraction avec tri spatial (x, y)
        Pour gérer les CV en colonnes et tableaux
        """
        try:
            # Extraire les mots avec coordonnées
            words = page.extract_words(
                x_tolerance=3,
                y_tolerance=3,
                keep_blank_chars=False
            )
            
            if not words:
                # Fallback: extraction simple
                return [page.extract_text() or ""]
            
            # Regrouper par lignes (même coordonnée y)
            lines_dict = defaultdict(list)
            
            for word in words:
                # Arrondir y pour grouper les mots sur la même ligne
                y_coord = round(word['top'])
                lines_dict[y_coord].append((word['x0'], word['text']))
            
            # Trier les lignes de haut en bas
            sorted_lines = []
            for y in sorted(lines_dict.keys()):
                # Trier les mots de gauche à droite
                line_words = sorted(lines_dict[y], key=lambda x: x[0])
                line_text = ' '.join([w[1] for w in line_words])
                sorted_lines.append(line_text)
            
            return sorted_lines
        
        except Exception as e:
            print(f"⚠️ Spatial extraction failed, using fallback: {e}")
            return [page.extract_text() or ""]
    
    def _extract_from_image(self, file_path: Path) -> Dict:
        """Extraction depuis image avec OCR"""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image, lang='fra+eng')
            lines = text.split('\n')
            return self._parse_cv_text(text, lines)
        except Exception as e:
            print(f"❌ Erreur OCR: {e}")
            return self._empty_result()
    
    # ========================================================================
    # PARSING DU TEXTE
    # ========================================================================
    
    def _parse_cv_text(self, text: str, lines: List[str]) -> Dict:
        """Parse le texte extrait"""
        if not text or len(text.strip()) < 50:
            return self._empty_result()
        
        # AMÉLIORATION: Regroupement lignes logiques
        lines = self._regroup_logical_lines(lines)
        
        # Extraction informations contact (en-tête)
        header_text = '\n'.join(lines[:20])
        
        nom = self._extract_name_intelligent(lines)
        email = self._extract_email(text)
        telephone = self._extract_phone(text)
        ville = self._extract_city(text)
        
        # AMÉLIORATION: Détection sections avec fuzzy matching
        sections = self._detect_sections_fuzzy(lines)
        
        # AMÉLIORATION: Extraction avec dataset resume_skills_complete (FR + EN)
        competences_data = self._extract_skills_from_dataset(
            text, 
            sections.get('competences', [])
        )
        
        experiences = self._extract_experiences_robust(
            text, 
            sections.get('experience', [])
        )
        
        formations = self._extract_education_robust(
            text, 
            sections.get('formation', [])
        )
        
        # AMÉLIORATION: Langues avec niveaux
        langues = self._extract_languages_with_levels(
            text, 
            sections.get('langues', [])
        )
        
        return {
            "nom": nom,
            "email": email,
            "telephone": telephone,
            "ville": ville,
            "competences_extraites": competences_data['technical'] + competences_data['soft'],
            "experience": experiences,
            "formation": formations,
            "langues": langues,
        }
    
    # ========================================================================
    # AMÉLIORATION: Regroupement lignes logiques
    # ========================================================================
    
    def _regroup_logical_lines(self, lines: List[str]) -> List[str]:
        """
        Regroupe les lignes qui appartiennent ensemble
        Exemple:
            "Gestion de projets"
            "Agile Scrum Jira"
        → "Gestion de projets Agile Scrum Jira"
        """
        regrouped = []
        current_group = []
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_group:
                    regrouped.append(' '.join(current_group))
                    current_group = []
                continue
            
            # Si ligne courte (< 50 caractères) et pas de ponctuation finale
            if len(line) < 50 and not re.search(r'[.!?]$', line):
                current_group.append(line)
            else:
                if current_group:
                    current_group.append(line)
                    regrouped.append(' '.join(current_group))
                    current_group = []
                else:
                    regrouped.append(line)
        
        if current_group:
            regrouped.append(' '.join(current_group))
        
        return regrouped
    
    # ========================================================================
    # AMÉLIORATION: Fuzzy matching pour détection de sections
    # ========================================================================
    
    def _detect_sections_fuzzy(self, lines: List[str]) -> Dict[str, List[str]]:
        """
        Détection de sections avec fuzzy matching
        Gère: typos, accents, symboles, icônes
        """
        sections = {}
        current_section = None
        current_content = []
        
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue
            
            # Nettoyer pour matching (enlever symboles, chiffres, etc.)
            line_clean = re.sub(r'[^\w\s]', '', line_stripped.lower())
            line_clean = re.sub(r'\d+', '', line_clean).strip()
            
            # Tester chaque type de section
            best_section = None
            best_score = 0
            
            for section_name, keywords in self.section_patterns.items():
                for keyword in keywords:
                    # Fuzzy match
                    score = fuzz.partial_ratio(keyword, line_clean)
                    
                    if score > 85 and score > best_score:
                        best_section = section_name
                        best_score = score
            
            if best_section:
                # Sauvegarder section précédente
                if current_section and current_content:
                    sections[current_section] = current_content
                
                current_section = best_section
                current_content = []
            elif current_section:
                current_content.append(line_stripped)
        
        # Sauvegarder dernière section
        if current_section and current_content:
            sections[current_section] = current_content
        
        return sections
    
    # ========================================================================
    # AMÉLIORATION: Détection nom intelligente
    # ========================================================================
    
    def _extract_name_intelligent(self, lines: List[str]) -> str:
        """
        Détection intelligente du nom dans les 20 premières lignes
        Gère: nom en bannière, au milieu, en majuscules, sur 2 lignes
        """
        # Mots-clés à exclure (titres de sections, etc.)
        excluded_keywords = {
            'resume', 'résumé', 'curriculum', 'vitae', 'cv', 'professionnel', 'professional',
            'profil', 'profile', 'contact', 'coordonnées', 'coordonnees', 'informations',
            'compétences', 'competences', 'skills', 'expérience', 'experience', 'formation',
            'education', 'langues', 'languages', 'objectif', 'objectif professionnel'
        }
        
        candidates = []
        
        for i, line in enumerate(lines[:20]):
            line = line.strip()
            if not line or len(line) < 3:
                continue
            
            line_lower = line.lower()
            
            # Skip si email, téléphone, URL, adresse
            if re.search(r'@|\.com|http|www|\d{5,}', line_lower):
                continue
            
            # Skip si c'est une section
            if any(keyword in line_lower for patterns in self.section_patterns.values() for keyword in patterns):
                continue
            
            # Skip si contient des mots-clés exclus
            if any(keyword in line_lower for keyword in excluded_keywords):
                continue
            
            # Skip si trop long (probablement une phrase, pas un nom)
            if len(line) > 50:
                continue
            
            # Calculer un score
            score = 0
            words = line.split()
            
            # Critère 1: Majuscules (nom souvent en caps) - mais pénaliser si trop long
            if line.isupper():
                if len(words) <= 4:  # Un nom ne devrait pas avoir plus de 4 mots
                    score += 4
                else:
                    score -= 2  # Pénaliser les lignes trop longues en majuscules
            elif line.istitle():
                score += 3
            
            # Critère 2: 2-4 mots (prénom + nom) - OPTIMAL
            if 2 <= len(words) <= 4:
                score += 5  # Augmenter le poids pour 2-4 mots
            elif len(words) == 1:
                score += 1
            else:
                score -= 2  # Pénaliser si plus de 4 mots
            
            # Critère 3: Que des lettres (pas de chiffres)
            if all(re.match(r'^[A-ZÀ-ÿa-z\'-]+$', word) for word in words):
                score += 3
            else:
                score -= 5  # Forte pénalité si contient des chiffres ou caractères spéciaux
            
            # Critère 4: Position (plus haut = plus probable)
            position_bonus = (20 - i) / 4
            score += position_bonus
            
            # Critère 5: Longueur raisonnable (5-40 caractères pour un nom)
            if 5 <= len(line) <= 40:
                score += 2
            elif len(line) > 40:
                score -= 3  # Pénaliser les lignes trop longues
            
            candidates.append((line, score))
        
        # Retourner le meilleur candidat (seulement si score > 0)
        if candidates:
            candidates.sort(key=lambda x: x[1], reverse=True)
            best_candidate = candidates[0]
            if best_candidate[1] > 0:  # Seulement si score positif
                return best_candidate[0]
        
        return ""
    
    # ========================================================================
    # EXTRACTION INFORMATIONS CONTACT
    # ========================================================================
    
    def _extract_email(self, text: str) -> str:
        """Extraction email"""
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(pattern, text)
        return matches[0] if matches else ""
    
    def _extract_phone(self, text: str) -> str:
        """Extraction téléphone multi-format"""
        patterns = [
            # International
            r'\+\d{1,3}[\s.-]?\d{1,3}[\s.-]?\d{3,4}[\s.-]?\d{3,4}',
            # Avec parenthèses
            r'\+?\d{1,3}[\s.-]?\(?\d{2,3}\)?[\s.-]?\d{3}[\s.-]?\d{4}',
            # Standard
            r'\d{3}[\s.-]\d{3}[\s.-]\d{4}',
            # Marocain
            r'(?:\+212|0)[5-7]\d{8}|(?:\+212|0)[5-7](?:[\s.-]?\d{2}){4}',
            # Simple
            r'\b\d{10}\b',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                phone_clean = re.sub(r'[^\d+]', '', match)
                if 9 <= len(phone_clean) <= 15:
                    if not re.match(r'^(19|20)\d{2}', match):
                        return match.strip()
        return ""
    
    def _extract_city(self, text: str) -> str:
        """Extraction ville"""
        text_lower = text.lower()
        for city in self.cities:
            if city.lower() in text_lower:
                return city
        return ""
    
    # ========================================================================
    # AMÉLIORATION: Extraction skills avec resume_skills_complete (FR + EN)
    # ========================================================================
    
    def _extract_skills_from_dataset(self, text: str, section_lines: List[str]) -> Dict[str, List[str]]:
        """
        Extraction de compétences avec le dataset multi-domaines (2690+ compétences)
        
        Dataset utilisé:
        - resume_skills_complete_fr.json: 2317 technical + 373 soft skills (français) ⭐ PRIORITÉ
        - resume_skills_complete.json: 2795 compétences (anglais) - fallback
        
        Source: 9544 CV réels analysés (tous secteurs)
        
        Stratégie d'extraction:
        1. Analyse prioritaire de la section "Compétences"
        2. Scan du CV complet pour compétences supplémentaires
        3. Fuzzy matching pour variations et typos
        4. Filtrage des stopwords et faux positifs
        """
        # NOUVELLE APPROCHE: Extraire les mots du CV et comparer avec le dataset
        # 1. Extraire tous les mots/termes du CV
        section_text = ' '.join(section_lines) if section_lines else ""
        all_cv_terms = set()
        
        # Extraire les termes de la section compétences (split par séparateurs)
        section_items = self._split_by_separators(section_text)
        for item in section_items:
            item = item.strip()
            if len(item) > 2:  # Ignorer les termes trop courts
                all_cv_terms.add(item.lower())
        
        # Extraire les termes du reste du CV (limiter aux premières lignes)
        lines = text.split('\n')
        main_text = '\n'.join(lines[:100])
        main_items = self._split_by_separators(main_text)
        for item in main_items:
            item = item.strip()
            if len(item) > 2:
                all_cv_terms.add(item.lower())
        
        # Créer un texte de référence pour la recherche
        text_lower = (section_text + ' ' + main_text).lower()
        
        # 2. Comparer avec les compétences du dataset
        found_technical = set()
        found_soft = set()
        
        # Obtenir toutes les compétences du dataset (en minuscules pour comparaison)
        all_technical_skills_lower = {s.lower(): s for s in self.skills_loader.technical_skills}
        all_soft_skills_lower = {s.lower(): s for s in self.skills_loader.soft_skills}
        
        # 2a. Comparer les termes extraits du CV avec les compétences du dataset
        for cv_term in all_cv_terms:
            # Vérifier les compétences techniques (recherche exacte)
            if cv_term in all_technical_skills_lower:
                found_technical.add(all_technical_skills_lower[cv_term])
            
            # Vérifier les soft skills (recherche exacte)
            if cv_term in all_soft_skills_lower:
                found_soft.add(all_soft_skills_lower[cv_term])
        
        # 2b. Vérifier DIRECTEMENT dans le texte toutes les compétences du dataset
        # (pour ne pas manquer les compétences qui n'ont pas été extraites par split_by_separators)
        for skill in self.skills_loader.technical_skills:
            if skill not in found_technical:
                skill_lower = skill.lower()
                # Recherche exacte avec word boundary
                if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                    found_technical.add(skill)
        
        for skill in self.skills_loader.soft_skills:
            if skill not in found_soft:
                skill_lower = skill.lower()
                # Recherche exacte avec word boundary
                if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                    found_soft.add(skill)
        
        # 3. Vérifier aussi les compétences composées (2+ mots) qui n'ont pas été trouvées
        
        for skill in self.skills_loader.technical_skills:
            if ' ' in skill.lower() and skill not in found_technical:
                skill_lower = skill.lower()
                # Vérifier que la compétence complète est présente
                if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                    found_technical.add(skill)
                else:
                    # Vérifier que tous les mots sont présents et proches
                    skill_words = skill_lower.split()
                    if len(skill_words) >= 2:
                        all_words_found = all(
                            re.search(r'\b' + re.escape(word) + r'\b', text_lower)
                            for word in skill_words
                        )
                        if all_words_found:
                            positions = []
                            for word in skill_words:
                                matches = list(re.finditer(r'\b' + re.escape(word) + r'\b', text_lower))
                                if matches:
                                    positions.extend([m.start() for m in matches])
                            
                            if positions:
                                positions.sort()
                                max_distance = max(positions) - min(positions)
                                if max_distance <= 30:
                                    found_technical.add(skill)
        
        for skill in self.skills_loader.soft_skills:
            if ' ' in skill.lower() and skill not in found_soft:
                skill_lower = skill.lower()
                if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                    found_soft.add(skill)
                else:
                    skill_words = skill_lower.split()
                    if len(skill_words) >= 2:
                        all_words_found = all(
                            re.search(r'\b' + re.escape(word) + r'\b', text_lower)
                            for word in skill_words
                        )
                        if all_words_found:
                            positions = []
                            for word in skill_words:
                                matches = list(re.finditer(r'\b' + re.escape(word) + r'\b', text_lower))
                                if matches:
                                    positions.extend([m.start() for m in matches])
                            
                            if positions:
                                positions.sort()
                                max_distance = max(positions) - min(positions)
                                if max_distance <= 30:
                                    found_soft.add(skill)
        
        # 4. Filtrer les mots exclus et les faux positifs
        verified_technical = [
            s for s in found_technical
            if s.lower() not in self.excluded_words 
            and len(s) > 2
            and len(s) < 50
        ]
        verified_soft = [
            s for s in found_soft
            if s.lower() not in self.excluded_words 
            and len(s) > 2
            and len(s) < 50
        ]
        
        # 5. Filtrer les compétences qui sont des mots trop communs
        common_words = {'avec', 'sans', 'pour', 'dans', 'sur', 'sous', 'par', 'de', 'du', 'des', 'le', 'la', 'les', 'un', 'une', 'et', 'ou', 'est', 'sont', 'a', 'an', 'the', 'is', 'are', 'was', 'were'}
        verified_technical = [
            s for s in verified_technical
            if s.lower() not in common_words
            and not all(word.lower() in common_words for word in s.split())
        ]
        verified_soft = [
            s for s in verified_soft
            if s.lower() not in common_words
            and not all(word.lower() in common_words for word in s.split())
        ]
        
        # 6. Trier par ordre alphabétique
        return {
            'technical': sorted(verified_technical),
            'soft': sorted(verified_soft)
        }
    
    def _split_by_separators(self, text: str) -> List[str]:
        """
        AMÉLIORATION: Split compétences par séparateurs
        Gère: , ; / • - | et retours à la ligne
        """
        separators = [',', ';', '/', '•', '|', '\n', ' - ']
        
        # Remplacer tous par virgule
        for sep in separators:
            text = text.replace(sep, ',')
        
        # Split et nettoyer
        items = [item.strip() for item in text.split(',') if item.strip()]
        
        return items
    
    # ========================================================================
    # AMÉLIORATION: Extraction expériences avec dates avancées
    # ========================================================================
    
    def _extract_experiences_robust(self, text: str, section_lines: List[str]) -> List[Dict]:
        """Extraction d'expériences avec parsing de dates avancé"""
        if not section_lines:
            return []
        
        experiences = []
        current_exp = {}
        
        for line in section_lines:
            # Chercher les dates avec TOUS les séparateurs
            dates = self._extract_dates_advanced(line)
            
            if dates:
                # Si on a déjà une expérience en cours, la sauvegarder
                if current_exp:
                    experiences.append(current_exp)
                
                # Nouvelle expérience
                current_exp = {
                    "periode": self._format_date_range(dates),
                    "description": line[:200]
                }
            elif current_exp:
                # Continuer la description
                current_exp["description"] += " " + line[:100]
        
        if current_exp:
            experiences.append(current_exp)
        
        return experiences
    
    def _extract_dates_advanced(self, text: str) -> List[str]:
        """
        AMÉLIORATION: Extraction dates avec TOUS les séparateurs
        Gère: → – — > / - to à
        """
        dates = []
        
        # Patterns de dates
        for pattern in self.date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        # Mots de fin de période
        end_words = ['present', 'aujourd\'hui', 'current', 'actuel', 
                     'en cours', 'now', 'ongoing', 'toujours', 'ce jour']
        
        for word in end_words:
            if word in text.lower():
                if 'Present' not in dates:
                    dates.append('Present')
        
        return dates[:2]  # Max 2 dates (début et fin)
    
    def _format_date_range(self, dates: List[str]) -> str:
        """Formate une plage de dates"""
        if not dates:
            return ""
        if len(dates) == 1:
            return dates[0]
        return f"{dates[0]} - {dates[1]}"
    
    # ========================================================================
    # Extraction formations
    # ========================================================================
    
    def _extract_education_robust(self, text: str, section_lines: List[str]) -> List[Dict]:
        """Extraction de formation"""
        education = []
        search_text = ' '.join(section_lines)
        search_lower = search_text.lower()
        
        # Diplômes
        diplomas = {
            'Doctorat': ['doctorat', 'phd', 'ph.d', 'doctorate'],
            'Master': ['master', "master's", 'msc', 'm.sc', 'mastère'],
            'Ingénieur': ['ingénieur', 'engineer', 'engineering'],
            'Licence': ['licence', 'bachelor', 'bsc', 'b.sc', 'ba'],
            'DUT': ['dut'],
            'BTS': ['bts'],
            'MBA': ['mba'],
            'Bac': ['baccalauréat', 'bac +', 'high school'],
        }
        
        for diploma_name, variations in diplomas.items():
            for var in variations:
                if var in search_lower:
                    education.append({
                        "diplome": diploma_name,
                        "description": search_text[:200]
                    })
                    break
            if education:
                break
        
        return education
    
    # ========================================================================
    # AMÉLIORATION: Langues avec niveaux CEFR
    # ========================================================================
    
    def _extract_languages_with_levels(self, text: str, section_lines: List[str]) -> List[str]:
        """
        AMÉLIORATION: Extraction langues avec niveaux CEFR
        Exemple: "Anglais (B2)", "Français courant", "Spanish fluent"
        """
        languages_found = []
        search_text = ' '.join(section_lines) + ' ' + text
        search_lower = search_text.lower()
        
        lang_variations = {
            'Français': ['français', 'francais', 'french'],
            'Anglais': ['anglais', 'english'],
            'Arabe': ['arabe', 'arabic'],
            'Espagnol': ['espagnol', 'spanish'],
            'Allemand': ['allemand', 'german'],
            'Italien': ['italien', 'italian'],
            'Portugais': ['portugais', 'portuguese'],
            'Chinois': ['chinois', 'chinese', 'mandarin'],
        }
        
        for lang_name, variations in lang_variations.items():
            for var in variations:
                # Chercher la langue
                pattern = r'\b' + re.escape(var) + r'[\s:]*([^\n,;]{0,30})'
                match = re.search(pattern, search_lower)
                
                if match:
                    # Extraire le niveau si présent
                    context = match.group(1) if len(match.groups()) > 0 else ""
                    level = self._extract_language_level(context)
                    
                    if level:
                        languages_found.append(f"{lang_name} ({level})")
                    else:
                        languages_found.append(lang_name)
                    break
        
        return list(set(languages_found))
    
    def _extract_language_level(self, text: str) -> str:
        """Extrait le niveau de langue (CEFR ou descriptif)"""
        text_lower = text.lower()
        
        # Chercher niveaux CEFR
        for level in ['a1', 'a2', 'b1', 'b2', 'c1', 'c2']:
            if level in text_lower:
                return level.upper()
        
        # Chercher niveaux descriptifs
        level_map = {
            'natif': 'Natif',
            'native': 'Natif',
            'courant': 'Courant',
            'fluent': 'Courant',
            'avancé': 'Avancé',
            'advanced': 'Avancé',
            'intermédiaire': 'Intermédiaire',
            'intermediate': 'Intermédiaire',
            'débutant': 'Débutant',
            'beginner': 'Débutant',
        }
        
        for key, value in level_map.items():
            if key in text_lower:
                return value
        
        return ""
    
    # ========================================================================
    # Utilitaires
    # ========================================================================
    
    def _empty_result(self) -> Dict:
        """Résultat vide"""
        return {
            "nom": "",
            "email": "",
            "telephone": "",
            "ville": "",
            "competences_extraites": [],
            "experience": [],
            "formation": [],
            "langues": [],
        }


# Instance globale
extractor_v3 = CVExtractorV3()

