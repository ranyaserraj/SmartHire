"""
Service de matching intelligent entre CV et offres d'emploi
Calcule des scores de compatibilité basés sur plusieurs critères
"""
import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from rapidfuzz import fuzz
from sqlalchemy.orm import Session

from app.models.cv import CV
from app.models.offer import Offer

logger = logging.getLogger(__name__)


class MatchingService:
    """Service pour calculer le matching entre CV et offres"""
    
    def __init__(self):
        self.weights = {
            "competences": 0.40,      # 40% - Compétences techniques
            "experience": 0.20,       # 20% - Années d'expérience
            "localisation": 0.15,     # 15% - Proximité géographique
            "formation": 0.15,        # 15% - Niveau de formation
            "langues": 0.10,          # 10% - Langues parlées
        }
    
    def calculate_match_score(
        self,
        cv: CV,
        offer: Offer,
    ) -> Dict[str, any]:
        """
        Calcule le score de matching global entre un CV et une offre
        
        Args:
            cv: Le CV du candidat
            offer: L'offre d'emploi
        
        Returns:
            Dict avec le score et les détails
        """
        logger.info(f"🎯 Calcul matching: CV #{cv.id} vs Offre #{offer.id}")
        
        # Calculer les scores par critère
        competences_score = self._match_competences(cv, offer)
        experience_score = self._match_experience(cv, offer)
        localisation_score = self._match_localisation(cv, offer)
        formation_score = self._match_formation(cv, offer)
        langues_score = self._match_langues(cv, offer)
        
        # Score global pondéré
        score_global = (
            competences_score * self.weights["competences"] +
            experience_score * self.weights["experience"] +
            localisation_score * self.weights["localisation"] +
            formation_score * self.weights["formation"] +
            langues_score * self.weights["langues"]
        )
        
        # Calculer probabilité d'acceptation
        probabilite_acceptation = self._calculate_acceptance_probability(
            score_global,
            competences_score,
            experience_score
        )
        
        result = {
            "score_global": round(score_global, 1),
            "probabilite_acceptation": round(probabilite_acceptation, 1),
            "details": {
                "competences": {
                    "score": round(competences_score, 1),
                    "poids": self.weights["competences"] * 100,
                },
                "experience": {
                    "score": round(experience_score, 1),
                    "poids": self.weights["experience"] * 100,
                },
                "localisation": {
                    "score": round(localisation_score, 1),
                    "poids": self.weights["localisation"] * 100,
                },
                "formation": {
                    "score": round(formation_score, 1),
                    "poids": self.weights["formation"] * 100,
                },
                "langues": {
                    "score": round(langues_score, 1),
                    "poids": self.weights["langues"] * 100,
                },
            },
            "recommandations": self._generate_recommendations(
                competences_score,
                experience_score,
                localisation_score,
                formation_score,
                langues_score,
            ),
        }
        
        logger.info(f"✅ Score calculé: {score_global:.1f}% (acceptation: {probabilite_acceptation:.1f}%)")
        return result
    
    def get_skills_comparison(self, cv: CV, offer: Offer) -> Dict[str, List[str]]:
        """
        Compare les compétences et retourne les listes de compétences matchées/manquantes/extra
        
        Returns:
            Dict avec matched_skills, missing_skills, extra_skills
        """
        cv_competences = set([c.lower().strip() for c in (cv.competences_extraites or [])])
        offer_competences = set([c.lower().strip() for c in (offer.competences_requises or [])])
        
        matched_skills = []
        missing_skills = []
        extra_skills = []
        
        # Trouver les compétences matchées et manquantes
        for offer_skill in offer_competences:
            best_match = None
            best_score = 0
            
            for cv_skill in cv_competences:
                similarity = fuzz.ratio(offer_skill, cv_skill)
                if similarity > best_score:
                    best_score = similarity
                    best_match = cv_skill
            
            if best_score >= 80:  # Seuil de similarité
                matched_skills.append(offer_skill.title())
            else:
                missing_skills.append(offer_skill.title())
        
        # Compétences extra (dans le CV mais pas dans l'offre)
        for cv_skill in cv_competences:
            is_extra = True
            for offer_skill in offer_competences:
                similarity = fuzz.ratio(cv_skill, offer_skill)
                if similarity >= 80:
                    is_extra = False
                    break
            
            if is_extra:
                extra_skills.append(cv_skill.title())
        
        return {
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "extra_skills": extra_skills
        }
    
    def _match_competences(self, cv: CV, offer: Offer) -> float:
        """
        Compare les compétences du CV avec celles requises par l'offre
        Utilise fuzzy matching pour la similarité
        """
        cv_competences = set(cv.competences_extraites or [])
        offer_competences_requises = set(offer.competences_requises or [])
        offer_competences_souhaitees = set(offer.competences_souhaitees or [])
        
        if not offer_competences_requises and not offer_competences_souhaitees:
            return 70.0  # Score neutre si pas de compétences spécifiées
        
        # Compétences requises (critiques)
        score_requises = 0.0
        matches_requises = 0
        
        for comp_req in offer_competences_requises:
            best_match = 0.0
            for comp_cv in cv_competences:
                # Fuzzy matching pour gérer les variations (ex: "Python" vs "python")
                similarity = fuzz.ratio(comp_req.lower(), comp_cv.lower())
                best_match = max(best_match, similarity)
            
            if best_match >= 80:  # Seuil de similarité
                matches_requises += 1
                score_requises += best_match / 100
        
        if offer_competences_requises:
            score_requises = (score_requises / len(offer_competences_requises)) * 100
        else:
            score_requises = 100.0
        
        # Compétences souhaitées (bonus)
        score_souhaitees = 0.0
        if offer_competences_souhaitees:
            matches_souhaitees = 0
            for comp_souh in offer_competences_souhaitees:
                for comp_cv in cv_competences:
                    similarity = fuzz.ratio(comp_souh.lower(), comp_cv.lower())
                    if similarity >= 80:
                        matches_souhaitees += 1
                        break
            
            score_souhaitees = (matches_souhaitees / len(offer_competences_souhaitees)) * 100
        
        # Score final : 70% requises + 30% souhaitées
        score_final = (score_requises * 0.7) + (score_souhaitees * 0.3)
        
        logger.debug(f"  📊 Compétences: {score_final:.1f}% (requises: {score_requises:.1f}%, souhaitées: {score_souhaitees:.1f}%)")
        return score_final
    
    def _match_experience(self, cv: CV, offer: Offer) -> float:
        """
        Compare le niveau d'expérience
        """
        # Extraire les années d'expérience du CV (approximatif)
        # TODO: Améliorer l'extraction d'expérience dans CV Extractor
        cv_experience_years = self._estimate_experience_from_cv(cv)
        
        # Déterminer l'expérience requise depuis la description de l'offre
        offer_experience_required = self._extract_experience_from_description(offer.description or "")
        
        if offer_experience_required == 0:
            return 85.0  # Score neutre si pas d'expérience spécifiée
        
        # Calculer le score
        if cv_experience_years >= offer_experience_required:
            # Bonus si plus d'expérience (mais pas trop)
            if cv_experience_years <= offer_experience_required * 1.5:
                score = 100.0
            else:
                # Surqualification
                score = 90.0
        else:
            # Pénalité si moins d'expérience
            ratio = cv_experience_years / offer_experience_required
            score = ratio * 80  # Max 80% si exactement l'expérience requise
        
        logger.debug(f"  📊 Expérience: {score:.1f}% (CV: {cv_experience_years} ans, Offre: {offer_experience_required} ans)")
        return min(score, 100.0)
    
    def _match_localisation(self, cv: CV, offer: Offer) -> float:
        """
        Compare la localisation du candidat avec celle de l'offre
        """
        cv_ville = (cv.ville or "").lower().strip()
        offer_ville = (offer.ville or "").lower().strip()
        
        if not cv_ville or not offer_ville:
            return 70.0  # Score neutre
        
        # Matching exact
        if cv_ville == offer_ville:
            return 100.0
        
        # Fuzzy matching pour gérer les variations
        similarity = fuzz.ratio(cv_ville, offer_ville)
        
        if similarity >= 90:
            return 95.0
        elif similarity >= 70:
            return 80.0
        else:
            # Villes différentes mais possiblement dans la même région
            return 50.0
    
    def _match_formation(self, cv: CV, offer: Offer) -> float:
        """
        Compare le niveau de formation
        """
        # TODO: Extraire le niveau de formation du CV et de l'offre
        # Pour l'instant, score neutre
        return 80.0
    
    def _match_langues(self, cv: CV, offer: Offer) -> float:
        """
        Compare les langues parlées
        """
        # TODO: Extraire les langues du CV et de l'offre
        # Pour l'instant, score neutre
        return 85.0
    
    def _estimate_experience_from_cv(self, cv: CV) -> float:
        """
        Estime les années d'expérience depuis le CV
        """
        # Heuristique simple basée sur le contenu texte
        texte = (cv.contenu_texte or "").lower()
        
        # Chercher des patterns comme "5 ans d'expérience", "3+ years"
        import re
        patterns = [
            r"(\d+)\s*(?:ans?|years?)\s*(?:d[\'']|of)?\s*(?:experience|expérience)",
            r"(\d+)\+\s*(?:ans?|years?)",
        ]
        
        max_years = 0
        for pattern in patterns:
            matches = re.findall(pattern, texte)
            for match in matches:
                years = int(match)
                max_years = max(max_years, years)
        
        # Si aucune mention explicite, estimer depuis la date de création
        if max_years == 0:
            # Par défaut, supposer 2 ans
            max_years = 2
        
        return float(max_years)
    
    def _extract_experience_from_description(self, description: str) -> float:
        """
        Extrait l'expérience requise depuis la description de l'offre
        """
        description_lower = description.lower()
        
        import re
        patterns = [
            r"(\d+)\s*(?:ans?|years?)\s*(?:minimum|mini|min|d[\'']experience|d[\'']expérience|of experience)",
            r"(?:minimum|mini)\s*(?:de)?\s*(\d+)\s*(?:ans?|years?)",
            r"(\d+)\+\s*(?:ans?|years?)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description_lower)
            if matches:
                return float(matches[0])
        
        # Chercher des niveaux
        if "débutant" in description_lower or "junior" in description_lower:
            return 0.5
        elif "confirmé" in description_lower or "expérimenté" in description_lower:
            return 3.0
        elif "senior" in description_lower or "expert" in description_lower:
            return 5.0
        
        return 0.0  # Pas d'expérience spécifiée
    
    def _calculate_acceptance_probability(
        self,
        score_global: float,
        competences_score: float,
        experience_score: float,
    ) -> float:
        """
        Calcule la probabilité d'être accepté pour un entretien
        Basé sur le score global mais avec plus de poids sur compétences et expérience
        """
        # Formule : 60% score global + 30% compétences + 10% expérience
        probabilite = (
            score_global * 0.60 +
            competences_score * 0.30 +
            experience_score * 0.10
        )
        
        # Bonus si score global très élevé
        if score_global >= 90:
            probabilite = min(probabilite + 5, 100)
        
        return probabilite
    
    def _generate_recommendations(
        self,
        competences_score: float,
        experience_score: float,
        localisation_score: float,
        formation_score: float,
        langues_score: float,
    ) -> List[str]:
        """
        Génère des recommandations pour améliorer le matching
        """
        recommendations = []
        
        if competences_score < 70:
            recommendations.append("Ajoutez les compétences manquantes à votre CV")
        
        if experience_score < 70:
            recommendations.append("Mettez en avant vos expériences pertinentes")
        
        if localisation_score < 70:
            recommendations.append("Précisez votre mobilité géographique")
        
        if formation_score < 70:
            recommendations.append("Détaillez votre formation académique")
        
        if langues_score < 70:
            recommendations.append("Indiquez vos compétences linguistiques")
        
        if not recommendations:
            recommendations.append("Excellent profil pour cette offre !")
        
        return recommendations
    
    def match_cv_with_offers(
        self,
        cv: CV,
        offers: List[Offer],
        top_n: int = 10,
    ) -> List[Dict]:
        """
        Match un CV avec plusieurs offres et retourne les meilleures
        
        Args:
            cv: Le CV du candidat
            offers: Liste des offres à matcher
            top_n: Nombre de meilleures offres à retourner
        
        Returns:
            Liste des offres triées par score de matching
        """
        logger.info(f"🔍 Matching CV #{cv.id} avec {len(offers)} offres")
        
        results = []
        for offer in offers:
            try:
                match_result = self.calculate_match_score(cv, offer)
                
                results.append({
                    "offer": offer,
                    "score": match_result["score_global"],
                    "probabilite": match_result["probabilite_acceptation"],
                    "details": match_result["details"],
                    "recommandations": match_result["recommandations"],
                })
            except Exception as e:
                logger.error(f"❌ Erreur matching offre #{offer.id}: {e}")
                continue
        
        # Trier par score décroissant
        results.sort(key=lambda x: x["score"], reverse=True)
        
        # Retourner les top N
        top_results = results[:top_n]
        
        logger.info(f"✅ Top {len(top_results)} offres matchées (scores: {[r['score'] for r in top_results[:3]]})")
        return top_results

