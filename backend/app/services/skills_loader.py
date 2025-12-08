"""
Module pour charger et interroger le référentiel de compétences
Dataset: 2795 compétences de 9544 CV réels (tous secteurs)
"""
import json
from pathlib import Path
from typing import List, Dict, Set, Optional
from rapidfuzz import fuzz, process
import re


class SkillsLoader:
    """
    Charge et interroge le référentiel de compétences françaises
    
    Dataset: 2795 compétences de 9544 CV réels
    Source: Kaggle resume_data.csv (multi-domaines)
    """
    
    def __init__(self):
        self.skills_data = None
        self.technical_skills = set()
        self.soft_skills = set()
        self.all_skills = set()
        
        # Charger les compétences
        self._load_skills_data()
    
    def _load_skills_data(self):
        """Charge les données depuis le fichier local"""
        # Chemin vers les données
        data_dir = Path(__file__).parent.parent.parent / "data"
        
        # Datasets disponibles (par ordre de priorité)
        resume_complete_fr = data_dir / "resume_skills_complete_fr.json"
        resume_complete = data_dir / "resume_skills_complete.json"
         
        # 1. Priorité ABSOLUE: Dataset en FRANÇAIS (2795 compétences)
        if resume_complete_fr.exists():
            print("🎯 Chargement du dataset Multi-domaines FRANÇAIS...")
            print("   Source: 9544 CV réels, tous secteurs")
            self._load_from_json(resume_complete_fr)
        
        # 2. Dataset anglais (fallback si pas de version FR)
        elif resume_complete.exists():
            print("🎯 Chargement du dataset Multi-domaines (anglais)...")
            print("   ⚠️  Pensez à traduire: python translate_skills_to_french.py")
            self._load_from_json(resume_complete)
        
        # 3. Aucun dataset trouvé
        else:
            print("❌ Aucun dataset trouvé")
            print()
            print("📥 Pour créer le dataset:")
            print("   1. Téléchargez resume_data.csv depuis Kaggle")
            print("   2. Placez dans: backend/data/resume_data.csv")
            print("   3. Exécutez: python parse_resume_data.py")
            print("   4. Traduisez: python translate_skills_to_french.py")
            print("   5. Redémarrez le serveur")
            print()
            self._load_default_skills()
    
    def _load_from_json(self, json_path: Path):
        """Charge les compétences depuis le JSON"""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.technical_skills = set(data.get('technical_skills', []))
            self.soft_skills = set(data.get('soft_skills', []))
            self.all_skills = self.technical_skills | self.soft_skills
            
            print(f"✅ {len(self.all_skills)} compétences chargées")
            print(f"   - Techniques: {len(self.technical_skills)}")
            print(f"   - Soft skills: {len(self.soft_skills)}")
        
        except Exception as e:
            print(f"❌ Erreur lors du chargement JSON: {e}")
            self._load_default_skills()
    
    def _load_default_skills(self):
        """Charge une liste minimale de compétences par défaut"""
        self.technical_skills = {
            'Python', 'JavaScript', 'Java', 'C++', 'React', 'Angular',
            'Django', 'Flask', 'SQL', 'PostgreSQL', 'MongoDB', 'Docker',
            'Kubernetes', 'AWS', 'Azure', 'Git', 'Linux', 'API', 'REST'
        }
        self.soft_skills = {
            'Leadership', 'Communication', 'Teamwork', 'Problem Solving',
            'Critical Thinking', 'Creativity', 'Time Management'
        }
        self.all_skills = self.technical_skills | self.soft_skills
        print(f"⚠️ Utilisation de la liste par défaut ({len(self.all_skills)} compétences)")
    
    def search_skills(self, text: str, threshold: int = 80) -> Dict[str, List[str]]:
        """
        Recherche les compétences dans un texte en utilisant le dataset multi-domaines.
        
        Dataset utilisé:
        - resume_skills_complete_fr.json (priorité): 2690+ compétences en français
        - resume_skills_complete.json (fallback): version anglaise
        
        Méthodes:
        1. Recherche exacte par mots-clés (rapide et précis)
        2. Fuzzy matching pour variations, typos et synonymes
        3. Recherche partielle pour compétences composées
        
        Args:
            text: Texte à analyser (CV complet ou section)
            threshold: Seuil de similarité pour fuzzy matching (0-100, défaut: 80)
        
        Returns:
            Dict avec 'technical' et 'soft' skills trouvées
        """
        text_lower = text.lower()
        found_skills = {
            'technical': set(),
            'soft': set()
        }
        
        # 1. Recherche exacte avec frontières de mots (rapide et précis)
        for skill in self.technical_skills:
            skill_lower = skill.lower()
            # Recherche exacte avec word boundary (priorité)
            if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                found_skills['technical'].add(skill)
            # Recherche partielle pour compétences composées (ex: "Machine Learning")
            # MAIS seulement si la compétence contient au moins 2 mots
            elif ' ' in skill_lower:
                # Vérifier que tous les mots de la compétence sont présents
                skill_words = skill_lower.split()
                if len(skill_words) >= 2:
                    # Vérifier que tous les mots sont présents dans le texte
                    all_words_found = all(
                        re.search(r'\b' + re.escape(word) + r'\b', text_lower) 
                        for word in skill_words
                    )
                    if all_words_found:
                        # Vérifier aussi que les mots sont proches (dans un rayon de 50 caractères)
                        # Trouver les positions de chaque mot
                        positions = []
                        for word in skill_words:
                            matches = list(re.finditer(r'\b' + re.escape(word) + r'\b', text_lower))
                            if matches:
                                positions.extend([m.start() for m in matches])
                        
                        if positions:
                            # Vérifier que les positions sont proches
                            positions.sort()
                            max_distance = max(positions) - min(positions)
                            if max_distance <= 50:  # Les mots doivent être dans un rayon de 50 caractères
                                found_skills['technical'].add(skill)
        
        for skill in self.soft_skills:
            skill_lower = skill.lower()
            # Recherche exacte avec word boundary (priorité)
            if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                found_skills['soft'].add(skill)
            # Recherche partielle pour compétences composées
            elif ' ' in skill_lower:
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
                            if max_distance <= 50:
                                found_skills['soft'].add(skill)
        
        # 2. Fuzzy matching pour variations/typos (seulement si threshold >= 95)
        # Utiliser un threshold très élevé pour éviter les faux positifs
        # threshold=100 désactive complètement le fuzzy matching
        if 95 <= threshold < 100:
            # Créer des segments de texte (phrases, groupes de mots)
            text_segments = []
            
            # Diviser par lignes et ponctuation forte
            for line in text.split('\n'):
                # Diviser par virgules, points-virgules, tirets
                for segment in re.split(r'[,;•|\n]', line):
                    segment = segment.strip()
                    # Filtrer les segments trop courts ou trop longs
                    if 3 <= len(segment) <= 100:
                        text_segments.append(segment)
            
            # Fuzzy matching pour technical skills (threshold très élevé)
            for skill in self.technical_skills:
                if skill in found_skills['technical']:
                    continue  # Déjà trouvé
                
                skill_lower = skill.lower()
                skill_words = skill_lower.split()
                
                # Comparer avec chaque segment
                for segment in text_segments:
                    segment_lower = segment.lower()
                    
                    # Vérifier que le segment contient au moins 70% des mots de la compétence
                    segment_words = segment_lower.split()
                    matching_words = sum(1 for word in skill_words if word in segment_lower)
                    if len(skill_words) > 0 and matching_words / len(skill_words) < 0.7:
                        continue
                    
                    # Utiliser ratio (exact) au lieu de partial_ratio pour être plus strict
                    score = fuzz.ratio(skill_lower, segment_lower)
                    if score >= threshold:
                        found_skills['technical'].add(skill)
                        break
            
            # Fuzzy matching pour soft skills (threshold très élevé)
            for skill in self.soft_skills:
                if skill in found_skills['soft']:
                    continue
                
                skill_lower = skill.lower()
                skill_words = skill_lower.split()
                
                for segment in text_segments:
                    segment_lower = segment.lower()
                    
                    # Vérifier que le segment contient au moins 70% des mots de la compétence
                    segment_words = segment_lower.split()
                    matching_words = sum(1 for word in skill_words if word in segment_lower)
                    if len(skill_words) > 0 and matching_words / len(skill_words) < 0.7:
                        continue
                    
                    score = fuzz.ratio(skill_lower, segment_lower)
                    if score >= threshold:
                        found_skills['soft'].add(skill)
                        break
        
        return {
            'technical': sorted(list(found_skills['technical'])),
            'soft': sorted(list(found_skills['soft']))
        }
    
    def is_technical_skill(self, skill: str) -> bool:
        """Vérifie si une compétence est technique"""
        return skill in self.technical_skills
    
    def is_soft_skill(self, skill: str) -> bool:
        """Vérifie si une compétence est une soft skill"""
        return skill in self.soft_skills
    
    def get_all_skills(self) -> List[str]:
        """Retourne toutes les compétences"""
        return sorted(list(self.all_skills))
    
    def get_stats(self) -> Dict:
        """Retourne les statistiques du dataset chargé"""
        return {
            'total_skills': len(self.all_skills),
            'technical_skills': len(self.technical_skills),
            'soft_skills': len(self.soft_skills)
        }


# Instance globale (singleton)
_skills_loader = None

def get_skills_loader() -> SkillsLoader:
    """Retourne l'instance globale du loader (singleton)"""
    global _skills_loader
    if _skills_loader is None:
        _skills_loader = SkillsLoader()
    return _skills_loader

