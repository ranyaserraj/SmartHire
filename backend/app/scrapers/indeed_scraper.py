"""
Scraper pour Indeed.ma - Offres d'emploi au Maroc
"""
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime, date
import time
import re
from .base_scraper import BaseScraper
from ..models.offer import ScrapedOffer
from ..core.config import settings
from ..services.skills_loader import get_skills_loader


class IndeedScraper(BaseScraper):
    """Scraper pour Indeed.ma - Offres d'emploi au Maroc"""
    
    def __init__(self):
        super().__init__()
        self.source_site = "indeed"
        self.base_url = "https://ma.indeed.com"
        self.ua = UserAgent()
        self.skills_loader = get_skills_loader()
    
    def scrape(
        self, 
        query: str = "développeur", 
        location: str = "Maroc",
        max_offers: int = None
    ) -> List[Dict]:
        """
        Scrape les offres d'emploi depuis Indeed.ma
        
        Args:
            query: Terme de recherche (ex: "développeur", "ingénieur")
            location: Localisation (ex: "Casablanca", "Rabat", "Maroc")
            max_offers: Nombre maximum d'offres à scraper
        
        Returns:
            Liste de dictionnaires contenant les offres
        """
        max_offers = max_offers or settings.SCRAPING_MAX_OFFERS
        offers = []
        start = 0
        
        # Créer une session pour maintenir les cookies
        session = requests.Session()
        
        # Headers réalistes (simuler un navigateur réel)
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        headers = {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "fr-FR,fr;q=0.9,ar-MA;q=0.8,ar;q=0.7,en-US;q=0.6,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
            "DNT": "1",
        }
        session.headers.update(headers)
        
        try:
            # Étape 1: Visiter la page d'accueil pour obtenir les cookies
            print(f"🌐 Connexion à Indeed.ma...")
            home_response = session.get(
                self.base_url,
                timeout=settings.SCRAPING_TIMEOUT,
                allow_redirects=True
            )
            home_response.raise_for_status()
            print(f"   ✅ Connexion réussie")
            
            # Délai avant de continuer
            time.sleep(settings.SCRAPING_DELAY)
            
            while len(offers) < max_offers:
                # Construire l'URL de recherche
                url = f"{self.base_url}/jobs"
                params = {
                    "q": query,
                    "l": location,
                    "start": start
                }
                
                print(f"🔍 Scraping Indeed: {query} à {location} (page {start // 10 + 1})...")
                
                # Mettre à jour le Referer
                session.headers["Referer"] = self.base_url if start == 0 else f"{self.base_url}/jobs?q={query}&l={location}&start={start-10}"
                
                # Faire la requête avec session
                response = session.get(
                    url, 
                    params=params, 
                    timeout=settings.SCRAPING_TIMEOUT,
                    allow_redirects=True
                )
                
                # Vérifier si on est bloqué
                if response.status_code == 403:
                    print(f"   ⚠️ Accès bloqué (403). Indeed a détecté le scraping.")
                    print(f"   💡 Suggestions:")
                    print(f"      - Augmenter le délai entre requêtes")
                    print(f"      - Utiliser un proxy")
                    print(f"      - Utiliser Selenium avec un vrai navigateur")
                    break
                
                response.raise_for_status()
                
                # Parser le HTML
                soup = BeautifulSoup(response.content, "html.parser")
                
                # Trouver les cartes d'offres
                # Indeed utilise des divs avec data-jk (job key)
                job_cards = soup.find_all("div", {"data-jk": True})
                
                if not job_cards:
                    # Essayer d'autres sélecteurs
                    job_cards = soup.find_all("a", {"data-jk": True})
                    if not job_cards:
                        # Sélecteur alternatif
                        job_cards = soup.find_all("div", class_=re.compile(r"job_seen_beacon|jobsearch-SerpJobCard"))
                
                if not job_cards:
                    print(f"⚠️ Aucune offre trouvée sur la page {start // 10 + 1}")
                    break
                
                print(f"   📋 {len(job_cards)} offres trouvées sur cette page")
                
                # Parser chaque offre
                for card in job_cards:
                    if len(offers) >= max_offers:
                        break
                    
                    try:
                        offer = self.parse_offer(card, soup)
                        if offer:
                            offers.append(offer)
                    except Exception as e:
                        print(f"   ⚠️ Erreur lors du parsing d'une offre: {e}")
                        continue
                
                # Vérifier s'il y a une page suivante
                next_button = soup.find("a", {"aria-label": re.compile(r"Suivant|Next", re.I)})
                if not next_button:
                    # Essayer d'autres sélecteurs pour la pagination
                    next_button = soup.find("a", {"data-testid": "pagination-page-next"})
                
                if not next_button or len(offers) >= max_offers:
                    break
                
                start += 10  # Indeed affiche 10 offres par page
                
                # Délai entre les requêtes (rate limiting)
                time.sleep(settings.SCRAPING_DELAY)
        
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur réseau lors du scraping Indeed: {e}")
        except Exception as e:
            print(f"❌ Erreur lors du scraping Indeed: {e}")
            import traceback
            traceback.print_exc()
        
        print(f"✅ {len(offers)} offres scrapées depuis Indeed")
        return offers
    
    def parse_offer(self, card, soup: BeautifulSoup = None) -> Optional[Dict]:
        """
        Parse une carte d'offre Indeed
        
        Args:
            card: Élément BeautifulSoup de la carte d'offre
            soup: BeautifulSoup du document complet (pour récupérer plus de détails)
        
        Returns:
            Dictionnaire contenant les données de l'offre ou None
        """
        try:
            # Extraire le job key (ID unique Indeed)
            job_key = card.get("data-jk") or card.find("a", {"data-jk": True})
            if isinstance(job_key, dict):
                job_key = job_key.get("data-jk")
            elif hasattr(job_key, "get"):
                job_key = job_key.get("data-jk")
            
            if not job_key:
                return None
            
            # Titre du poste
            title_elem = (
                card.find("h2", class_="jobTitle") or
                card.find("a", {"data-jk": True}) or
                card.find("h2") or
                card.find("span", {"title": True})
            )
            
            if title_elem:
                if title_elem.name == "a":
                    titre = title_elem.get_text(strip=True)
                    url_relative = title_elem.get("href", "")
                elif title_elem.get("title"):
                    titre = title_elem.get("title")
                    url_relative = title_elem.find_parent("a", href=True)
                    if url_relative:
                        url_relative = url_relative.get("href", "")
                    else:
                        url_relative = ""
                else:
                    titre = title_elem.get_text(strip=True)
                    link_elem = card.find("a", href=True)
                    url_relative = link_elem.get("href", "") if link_elem else ""
            else:
                titre = "Titre non disponible"
                url_relative = ""
            
            # Construire l'URL complète
            if url_relative:
                if url_relative.startswith("http"):
                    url_source = url_relative
                elif url_relative.startswith("/"):
                    url_source = f"{self.base_url}{url_relative}"
                else:
                    url_source = f"{self.base_url}/viewjob?jk={job_key}"
            else:
                url_source = f"{self.base_url}/viewjob?jk={job_key}"
            
            # Entreprise
            company_elem = (
                card.find("span", {"data-testid": "company-name"}) or
                card.find("span", class_="companyName") or
                card.find("a", {"data-testid": "company-name"}) or
                card.find("span", class_=re.compile(r"company|employer", re.I))
            )
            entreprise = company_elem.get_text(strip=True) if company_elem else None
            
            # Localisation
            location_elem = (
                card.find("div", {"data-testid": "text-location"}) or
                card.find("span", class_="location") or
                card.find("div", class_=re.compile(r"location", re.I))
            )
            localisation = location_elem.get_text(strip=True) if location_elem else None
            
            # Extraire la ville de la localisation
            ville = None
            if localisation:
                # Essayer d'extraire la ville (premier mot ou avant la virgule)
                ville_match = re.search(r"^([^,]+)", localisation)
                if ville_match:
                    ville = ville_match.group(1).strip()
                    # Nettoyer (enlever "Maroc", "Morocco", etc.)
                    ville = re.sub(r"\b(Maroc|Morocco|Morocco)\b", "", ville, flags=re.I).strip()
                    if not ville:
                        ville = localisation.split(",")[0].strip() if "," in localisation else localisation.strip()
            
            # Salaire
            salary_elem = (
                card.find("div", {"data-testid": "attribute_snippet_testid"}) or
                card.find("span", class_="salaryText") or
                card.find("span", class_=re.compile(r"salary", re.I))
            )
            salaire = salary_elem.get_text(strip=True) if salary_elem else None
            
            # Type de contrat (peut être dans le snippet)
            snippet_elem = card.find("div", class_="summary") or card.find("div", class_="job-snippet")
            type_contrat = None
            if snippet_elem:
                snippet_text = snippet_elem.get_text()
                # Chercher des mots-clés de type de contrat
                contrat_patterns = {
                    "CDI": r"\bCDI\b",
                    "CDD": r"\bCDD\b",
                    "Stage": r"\b(Stage|Stagiaire)\b",
                    "Freelance": r"\b(Freelance|Indépendant|Freelancer)\b",
                    "Temps partiel": r"\b(Temps partiel|Part-time)\b",
                }
                for contrat_type, pattern in contrat_patterns.items():
                    if re.search(pattern, snippet_text, re.I):
                        type_contrat = contrat_type
                        break
            
            # Description (résumé depuis la carte)
            description = snippet_elem.get_text(strip=True) if snippet_elem else ""
            
            # Date de publication
            date_elem = (
                card.find("span", {"data-testid": "myJobsStateDate"}) or
                card.find("span", class_="date") or
                card.find("span", class_=re.compile(r"date", re.I))
            )
            date_publication = None
            if date_elem:
                date_text = date_elem.get_text(strip=True)
                # Parser les dates relatives (ex: "Il y a 2 jours")
                date_publication = self._parse_relative_date(date_text)
            
            # Extraire les compétences de la description
            competences_requises = []
            competences_souhaitees = []
            
            if description:
                # Utiliser le skills_loader pour extraire les compétences
                skills_result = self.skills_loader.search_skills(description, threshold=85)
                competences_requises = skills_result.get('technical', [])
                competences_souhaitees = skills_result.get('soft', [])
            
            return {
                "titre": titre,
                "entreprise": entreprise,
                "description": description[:2000] if description else "Description non disponible",  # Limiter à 2000 caractères
                "localisation": localisation,
                "ville": ville,
                "type_contrat": type_contrat,
                "salaire": salaire,
                "url_source": url_source,
                "source_site": self.source_site,
                "date_publication": date_publication,
                "competences_requises": competences_requises[:20],  # Limiter à 20 compétences
                "competences_souhaitees": competences_souhaitees[:10],  # Limiter à 10 soft skills
            }
        
        except Exception as e:
            print(f"   ⚠️ Erreur dans parse_offer: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _parse_relative_date(self, date_text: str) -> Optional[date]:
        """
        Parse une date relative Indeed (ex: "Il y a 2 jours", "Publié il y a 1 semaine")
        
        Args:
            date_text: Texte de la date relative
        
        Returns:
            Date ou None
        """
        try:
            from datetime import timedelta
            
            # Patterns pour dates relatives
            patterns = [
                (r"il y a (\d+) jour", "days"),
                (r"il y a (\d+) jours", "days"),
                (r"(\d+) jour", "days"),
                (r"(\d+) jours", "days"),
                (r"il y a (\d+) semaine", "weeks"),
                (r"il y a (\d+) semaines", "weeks"),
                (r"(\d+) semaine", "weeks"),
                (r"(\d+) semaines", "weeks"),
                (r"il y a (\d+) mois", "months"),
                (r"(\d+) mois", "months"),
                (r"aujourd'hui", "today"),
                (r"hier", "yesterday"),
            ]
            
            date_text_lower = date_text.lower()
            today = date.today()
            
            for pattern, unit in patterns:
                match = re.search(pattern, date_text_lower)
                if match:
                    if unit == "today":
                        return today
                    elif unit == "yesterday":
                        return date.today() - timedelta(days=1)
                    else:
                        value = int(match.group(1))
                        if unit == "days":
                            return today - timedelta(days=value)
                        elif unit == "weeks":
                            return today - timedelta(weeks=value)
                        elif unit == "months":
                            # Approximation: 1 mois = 30 jours
                            return today - timedelta(days=value * 30)
            
            # Si aucune correspondance, retourner None
            return None
        
        except Exception as e:
            print(f"   ⚠️ Erreur lors du parsing de la date: {e}")
            return None
    
    def save_to_db(self, offers: List[Dict], db: Session) -> int:
        """
        Sauvegarder les offres en base de données
        
        Args:
            offers: Liste de dictionnaires d'offres
            db: Session SQLAlchemy
        
        Returns:
            Nombre d'offres sauvegardées
        """
        saved_count = 0
        updated_count = 0
        
        for offer_data in offers:
            try:
                # Vérifier si l'offre existe déjà (par URL unique)
                existing = db.query(ScrapedOffer).filter(
                    ScrapedOffer.url_source == offer_data["url_source"]
                ).first()
                
                if existing:
                    # Mettre à jour l'offre existante
                    for key, value in offer_data.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.date_scraping = datetime.utcnow()
                    existing.est_active = True  # Réactiver si elle était désactivée
                    updated_count += 1
                else:
                    # Créer une nouvelle offre
                    new_offer = ScrapedOffer(**offer_data)
                    db.add(new_offer)
                    saved_count += 1
            
            except Exception as e:
                print(f"   ⚠️ Erreur lors de la sauvegarde d'une offre: {e}")
                continue
        
        try:
            db.commit()
            print(f"✅ {saved_count} nouvelles offres sauvegardées, {updated_count} offres mises à jour")
        except Exception as e:
            print(f"❌ Erreur lors du commit: {e}")
            db.rollback()
            return 0
        
        return saved_count + updated_count

