"""
Scraper pour Emploi.ma - Offres d'emploi au Maroc
"""
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
import time
import re
from .base_scraper import BaseScraper
from ..models.offer import ScrapedOffer
from ..core.config import settings
from ..services.skills_loader import get_skills_loader


class EmploiMaScraper(BaseScraper):
    """Scraper pour Emploi.ma - Offres d'emploi au Maroc"""
    
    def __init__(self):
        super().__init__()
        self.source_site = "emploi_ma"
        self.base_url = "https://www.emploi.ma"
        self.ua = UserAgent()
        self.skills_loader = get_skills_loader()
    
    def scrape(
        self, 
        query: str = "développeur", 
        location: str = None,
        max_offers: int = None
    ) -> List[Dict]:
        """
        Scrape les offres d'emploi depuis Emploi.ma
        
        Args:
            query: Terme de recherche (ex: "développeur", "ingénieur")
            location: Localisation (optionnel)
            max_offers: Nombre maximum d'offres à scraper
        
        Returns:
            Liste de dictionnaires contenant les offres
        """
        max_offers = max_offers or settings.SCRAPING_MAX_OFFERS
        offers = []
        page = 1
        
        # Créer une session
        session = requests.Session()
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "fr-FR,fr;q=0.9,ar;q=0.8,en-US;q=0.7,en;q=0.6",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        session.headers.update(headers)
        
        try:
            # Construire l'URL de recherche
            search_url = f"{self.base_url}/offres-emploi"
            params = {
                "keywords": query,
            }
            if location:
                params["location"] = location
            
            while len(offers) < max_offers:
                params["page"] = page
                
                print(f"🔍 Scraping Emploi.ma: {query} (page {page})...")
                
                response = session.get(
                    search_url,
                    params=params,
                    timeout=settings.SCRAPING_TIMEOUT
                )
                
                if response.status_code == 403:
                    print(f"   ⚠️ Accès bloqué (403)")
                    break
                
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, "html.parser")
                
                # Chercher les offres (sélecteurs à ajuster selon la structure réelle)
                # Essayer plusieurs sélecteurs possibles
                offer_cards = (
                    soup.find_all("div", class_=re.compile(r"job|offer|poste|emploi", re.I)) or
                    soup.find_all("article", class_=re.compile(r"job|offer|poste", re.I)) or
                    soup.find_all("li", class_=re.compile(r"job|offer|poste", re.I)) or
                    soup.find_all("div", {"data-job-id": True})
                )
                
                if not offer_cards:
                    # Essayer de trouver tous les liens vers des offres
                    links = soup.find_all("a", href=re.compile(r"/offre|/job|/emploi|/poste", re.I))
                    if links:
                        print(f"   📋 {len(links)} liens d'offres trouvés")
                        # Pour chaque lien, extraire les informations depuis la page parente
                        for link in links[:max_offers]:
                            if len(offers) >= max_offers:
                                break
                            try:
                                offer = self.parse_offer_from_link(link, soup)
                                if offer:
                                    offers.append(offer)
                            except Exception as e:
                                print(f"   ⚠️ Erreur parsing: {e}")
                                continue
                
                if not offer_cards and not links:
                    print(f"   ⚠️ Aucune offre trouvée sur la page {page}")
                    # Sauvegarder le HTML pour analyse
                    if page == 1:
                        with open("emploi_ma_page.html", "w", encoding="utf-8") as f:
                            f.write(soup.prettify())
                        print(f"   💾 HTML sauvegardé dans emploi_ma_page.html pour analyse")
                    break
                
                # Parser les offres trouvées
                for card in offer_cards:
                    if len(offers) >= max_offers:
                        break
                    try:
                        offer = self.parse_offer(card, soup)
                        if offer:
                            offers.append(offer)
                    except Exception as e:
                        print(f"   ⚠️ Erreur parsing: {e}")
                        continue
                
                # Vérifier s'il y a une page suivante
                next_button = soup.find("a", string=re.compile(r"Suivant|Next|»", re.I))
                if not next_button:
                    break
                
                page += 1
                time.sleep(settings.SCRAPING_DELAY)
        
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur réseau lors du scraping Emploi.ma: {e}")
        except Exception as e:
            print(f"❌ Erreur lors du scraping Emploi.ma: {e}")
            import traceback
            traceback.print_exc()
        
        print(f"✅ {len(offers)} offres scrapées depuis Emploi.ma")
        return offers
    
    def parse_offer(self, card, soup: BeautifulSoup = None) -> Optional[Dict]:
        """Parse une carte d'offre Emploi.ma"""
        try:
            # Titre
            title_elem = (
                card.find("h2") or
                card.find("h3") or
                card.find("a", class_=re.compile(r"title|titre|job-title", re.I)) or
                card.find("a", href=re.compile(r"/offre|/job", re.I))
            )
            
            if not title_elem:
                return None
            
            if title_elem.name == "a":
                titre = title_elem.get_text(strip=True)
                url_relative = title_elem.get("href", "")
            else:
                titre = title_elem.get_text(strip=True)
                link_elem = card.find("a", href=True)
                url_relative = link_elem.get("href", "") if link_elem else ""
            
            if not titre or titre == "":
                return None
            
            # URL complète
            if url_relative:
                if url_relative.startswith("http"):
                    url_source = url_relative
                elif url_relative.startswith("/"):
                    url_source = f"{self.base_url}{url_relative}"
                else:
                    url_source = f"{self.base_url}/{url_relative}"
            else:
                return None
            
            # Entreprise
            company_elem = (
                card.find("span", class_=re.compile(r"company|entreprise|employer", re.I)) or
                card.find("div", class_=re.compile(r"company|entreprise", re.I)) or
                card.find("a", class_=re.compile(r"company|entreprise", re.I))
            )
            entreprise = company_elem.get_text(strip=True) if company_elem else None
            
            # Localisation
            location_elem = (
                card.find("span", class_=re.compile(r"location|ville|localisation", re.I)) or
                card.find("div", class_=re.compile(r"location|ville", re.I))
            )
            localisation = location_elem.get_text(strip=True) if location_elem else None
            
            # Ville
            ville = None
            if localisation:
                ville_match = re.search(r"^([^,]+)", localisation)
                if ville_match:
                    ville = ville_match.group(1).strip()
            
            # Description
            desc_elem = (
                card.find("p", class_=re.compile(r"description|summary|resume", re.I)) or
                card.find("div", class_=re.compile(r"description|summary", re.I)) or
                card.find("span", class_=re.compile(r"description", re.I))
            )
            description = desc_elem.get_text(strip=True) if desc_elem else ""
            
            # Type de contrat
            type_contrat = None
            if description:
                contrat_patterns = {
                    "CDI": r"\bCDI\b",
                    "CDD": r"\bCDD\b",
                    "Stage": r"\b(Stage|Stagiaire)\b",
                    "Freelance": r"\b(Freelance|Indépendant)\b",
                }
                for contrat_type, pattern in contrat_patterns.items():
                    if re.search(pattern, description, re.I):
                        type_contrat = contrat_type
                        break
            
            # Extraire les compétences
            competences_requises = []
            competences_souhaitees = []
            
            if description:
                skills_result = self.skills_loader.search_skills(description, threshold=85)
                competences_requises = skills_result.get('technical', [])
                competences_souhaitees = skills_result.get('soft', [])
            
            return {
                "titre": titre,
                "entreprise": entreprise,
                "description": description[:2000] if description else "Description non disponible",
                "localisation": localisation,
                "ville": ville,
                "type_contrat": type_contrat,
                "salaire": None,
                "url_source": url_source,
                "source_site": self.source_site,
                "date_publication": None,
                "competences_requises": competences_requises[:20],
                "competences_souhaitees": competences_souhaitees[:10],
            }
        
        except Exception as e:
            print(f"   ⚠️ Erreur dans parse_offer: {e}")
            return None
    
    def parse_offer_from_link(self, link, soup: BeautifulSoup) -> Optional[Dict]:
        """Parse une offre depuis un lien"""
        try:
            titre = link.get_text(strip=True)
            url_relative = link.get("href", "")
            
            if not titre or not url_relative:
                return None
            
            # Trouver le conteneur parent pour extraire plus d'infos
            parent = link.find_parent(["div", "li", "article"])
            
            return {
                "titre": titre,
                "entreprise": None,
                "description": "",
                "localisation": None,
                "ville": None,
                "type_contrat": None,
                "salaire": None,
                "url_source": f"{self.base_url}{url_relative}" if url_relative.startswith("/") else url_relative,
                "source_site": self.source_site,
                "date_publication": None,
                "competences_requises": [],
                "competences_souhaitees": [],
            }
        except Exception as e:
            return None
    
    def save_to_db(self, offers: List[Dict], db: Session) -> int:
        """Sauvegarder les offres en base de données"""
        saved_count = 0
        updated_count = 0
        
        for offer_data in offers:
            try:
                existing = db.query(ScrapedOffer).filter(
                    ScrapedOffer.url_source == offer_data["url_source"]
                ).first()
                
                if existing:
                    for key, value in offer_data.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.date_scraping = datetime.utcnow()
                    existing.est_active = True
                    updated_count += 1
                else:
                    new_offer = ScrapedOffer(**offer_data)
                    db.add(new_offer)
                    saved_count += 1
            
            except Exception as e:
                print(f"   ⚠️ Erreur lors de la sauvegarde: {e}")
                continue
        
        try:
            db.commit()
            print(f"✅ {saved_count} nouvelles offres sauvegardées, {updated_count} offres mises à jour")
        except Exception as e:
            print(f"❌ Erreur lors du commit: {e}")
            db.rollback()
            return 0
        
        return saved_count + updated_count

