"""
Scraper pour m-job.ma - Offres d'emploi au Maroc
Utilise Selenium pour gérer le chargement JavaScript
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
import time
import re
from .base_scraper import BaseScraper
from ..models.offer import ScrapedOffer
from ..core.config import settings
from ..services.skills_loader import get_skills_loader


class MJobScraper(BaseScraper):
    """Scraper pour m-job.ma - Utilise Selenium pour JavaScript"""
    
    def __init__(self):
        super().__init__()
        self.source_site = "m-job"
        self.base_url = "https://www.m-job.ma"
        self.skills_loader = get_skills_loader()
        self.driver = None
    
    def _get_driver(self):
        """Créer et configurer le driver Selenium"""
        if self.driver is None:
            print("   🔧 Initialisation du driver Selenium...")
            import sys
            sys.stdout.flush()
            
            try:
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                chrome_options.add_experimental_option('useAutomationExtension', False)
                chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
                
                print("   📥 Téléchargement/installation du ChromeDriver...")
                sys.stdout.flush()
                
                service = Service(ChromeDriverManager().install())
                
                print("   🚀 Création de l'instance Chrome...")
                sys.stdout.flush()
                
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                
                print("   ✅ Driver Selenium prêt")
                sys.stdout.flush()
            except Exception as e:
                print(f"   ❌ Erreur lors de l'initialisation du driver: {e}")
                import traceback
                traceback.print_exc()
                sys.stdout.flush()
                raise
        
        return self.driver
    
    def scrape(
        self, 
        query: str = None, 
        location: str = "Casablanca",
        max_offers: int = None
    ) -> List[Dict]:
        """
        Scrape les offres d'emploi depuis m-job.ma
        
        Args:
            query: Terme de recherche (optionnel)
            location: Localisation (ex: "Casablanca", "Rabat", "Maroc")
            max_offers: Nombre maximum d'offres à scraper
        
        Returns:
            Liste de dictionnaires contenant les offres
        """
        max_offers = max_offers or settings.SCRAPING_MAX_OFFERS
        offers = []
        
        try:
            print("   📋 Étape 1: Initialisation du driver...")
            import sys
            sys.stdout.flush()
            driver = self._get_driver()
            
            # Construire l'URL de recherche
            url = f"{self.base_url}/recherche"
            if location:
                url += f"?location={location}"
            if query:
                url += f"&q={query}" if "?" in url else f"?q={query}"
            
            print(f"   📋 Étape 2: Chargement de {url}...")
            sys.stdout.flush()
            
            try:
                driver.set_page_load_timeout(30)
                driver.get(url)
                print(f"   ✅ Page chargée")
                sys.stdout.flush()
            except Exception as e:
                print(f"   ❌ Erreur lors du chargement de la page: {e}")
                sys.stdout.flush()
                raise
            
            # Attendre que les offres se chargent
            print(f"   📋 Étape 3: Attente du chargement des offres...")
            sys.stdout.flush()
            
            wait = WebDriverWait(driver, 20)
            
            try:
                print(f"   ⏳ Attente de l'élément .offers-boxes...")
                sys.stdout.flush()
                wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".offers-boxes"))
                )
                print(f"   ✅ Élément trouvé")
                sys.stdout.flush()
            except Exception as e:
                print(f"   ⚠️ Timeout ou erreur lors de l'attente de l'élément: {e}")
                print(f"   🔍 Tentative de récupération du contenu de la page...")
                sys.stdout.flush()
            
            # Attendre un peu plus pour que toutes les offres se chargent
            time.sleep(3)
            
            # Obtenir le HTML après chargement JavaScript
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            
            # Trouver toutes les offres
            # Structure: .offers-boxes > .offer-box
            offer_cards = soup.find_all("div", class_="offer-box")
            
            print(f"📋 {len(offer_cards)} offres trouvées sur la page")
            sys.stdout.flush()
            
            for i, card in enumerate(offer_cards):
                if len(offers) >= max_offers:
                    break
                
                try:
                    print(f"   🔍 Traitement de l'offre {i+1}/{min(len(offer_cards), max_offers)}...")
                    sys.stdout.flush()
                    offer = self.parse_offer(card)
                    if offer:
                        offers.append(offer)
                except Exception as e:
                    print(f"   ⚠️ Erreur lors du parsing de l'offre {i+1}: {e}")
                    sys.stdout.flush()
                    continue
            
            # Gérer la pagination si nécessaire
            page = 1
            max_pages = 5
            
            while len(offers) < max_offers and page < max_pages:
                # Chercher le lien "Suivant" ou la pagination
                next_link = soup.find("a", string=re.compile(r"suivant|next|>", re.I))
                
                if not next_link:
                    # Chercher dans la pagination
                    pagination = soup.find("div", class_=re.compile(r"pagination", re.I))
                    if pagination:
                        next_link = pagination.find("a", href=re.compile(r"page=\d+", re.I))
                
                if not next_link:
                    break
                
                # Construire l'URL de la page suivante
                next_href = next_link.get("href", "")
                if next_href.startswith("http"):
                    next_url = next_href
                elif next_href.startswith("/"):
                    next_url = f"{self.base_url}{next_href}"
                else:
                    # Construire l'URL avec le paramètre de page
                    base_url = url.rstrip("/")
                    if "?" in base_url:
                        next_url = f"{base_url}&page={page + 1}"
                    else:
                        next_url = f"{base_url}?page={page + 1}"
                
                page += 1
                print(f"   📄 Passage à la page {page}...")
                sys.stdout.flush()
                
                try:
                    driver.get(next_url)
                    time.sleep(3)
                    
                    page_source = driver.page_source
                    soup = BeautifulSoup(page_source, "html.parser")
                    
                    offer_cards = soup.find_all("div", class_="offer-box")
                    print(f"📋 {len(offer_cards)} offres trouvées sur la page {page}")
                    sys.stdout.flush()
                    
                    for i, card in enumerate(offer_cards):
                        if len(offers) >= max_offers:
                            break
                        
                        try:
                            print(f"   🔍 Traitement de l'offre {len(offers)+1}/{max_offers} (page {page})...")
                            sys.stdout.flush()
                            offer = self.parse_offer(card)
                            if offer:
                                offers.append(offer)
                        except Exception as e:
                            print(f"   ⚠️ Erreur lors du parsing de l'offre: {e}")
                            sys.stdout.flush()
                            continue
                    
                except Exception as e:
                    print(f"   ⚠️ Erreur lors du chargement de la page {page}: {e}")
                    sys.stdout.flush()
                    break
        
        except Exception as e:
            print(f"❌ Erreur lors du scraping m-job.ma: {e}")
            import traceback
            traceback.print_exc()
        finally:
            pass
        
        print(f"✅ {len(offers)} offres scrapées depuis m-job.ma")
        return offers
    
    def parse_offer(self, card) -> Optional[Dict]:
        """
        Parse une carte d'offre m-job.ma
        
        Structure observée:
        <div class="offer-box">
          <div class="left-area">
            <div class="offer-heading">
              <h3 class="offer-title">
                <a href="/offres-emploi/...">Titre</a>
              </h3>
            </div>
            <div class="offer-img">
              <a href="/entreprise/...">...</a>
            </div>
            <div class="cat">
              <h5>Nom Entreprise</h5>
            </div>
            <div class="offer-body">
              <div class="location">
                <img ...> Ville
              </div>
              <p>Description...</p>
            </div>
          </div>
          <div class="right-area">
            <div class="date-buttons">
              <span>2 mois avant</span>
            </div>
          </div>
        </div>
        """
        try:
            # Titre et URL
            title_elem = card.find("h3", class_="offer-title")
            if not title_elem:
                return None
            
            title_link = title_elem.find("a")
            if not title_link:
                return None
            
            titre = title_link.get_text(strip=True)
            url_relative = title_link.get("href", "")
            
            if not titre or not url_relative:
                return None
            
            # URL complète
            if url_relative.startswith("http"):
                url_source = url_relative
            elif url_relative.startswith("/"):
                url_source = f"{self.base_url}{url_relative}"
            else:
                url_source = f"{self.base_url}/{url_relative}"
            
            # Entreprise - dans <div class="cat"> > <h5>
            entreprise = None
            cat_div = card.find("div", class_="cat")
            if cat_div:
                h5 = cat_div.find("h5")
                if h5:
                    entreprise = h5.get_text(strip=True)[:200]
            
            # Localisation - dans <div class="location">
            ville = None
            localisation = None
            location_div = card.find("div", class_="location")
            if location_div:
                location_text = location_div.get_text(strip=True)
                if location_text:
                    ville = location_text
                    localisation = f"{ville}, Maroc" if "Maroc" not in ville else ville
            
            # Description - dans <div class="offer-body"> > <p>
            description = ""
            offer_body = card.find("div", class_="offer-body")
            if offer_body:
                p_elem = offer_body.find("p")
                if p_elem:
                    description = p_elem.get_text(strip=True)
            
            # Date de publication - dans <div class="date-buttons"> > <span>
            date_publication = None
            date_buttons = card.find("div", class_="date-buttons")
            if date_buttons:
                span = date_buttons.find("span")
                if span:
                    date_text = span.get_text(strip=True)
                    date_publication = self._parse_date(date_text)
            
            # Type de contrat et salaire - à extraire depuis la page de détail
            type_contrat = None
            salaire = None
            
            # Extraire les compétences depuis la description
            competences_requises = []
            competences_souhaitees = []
            
            if description:
                skills_result = self.skills_loader.search_skills(description, threshold=85)
                competences_requises.extend(skills_result.get('technical', []))
                competences_souhaitees.extend(skills_result.get('soft', []))
            
            # Visiter la page de détail pour plus d'informations
            try:
                detail_info = self._extract_from_detail_page(url_source)
                if detail_info:
                    # Mettre à jour avec les infos de la page de détail
                    if detail_info.get("description"):
                        description = detail_info["description"]
                    if detail_info.get("type_contrat"):
                        type_contrat = detail_info["type_contrat"]
                    if detail_info.get("salaire"):
                        salaire = detail_info["salaire"]
                    if detail_info.get("entreprise") and not entreprise:
                        entreprise = detail_info["entreprise"]
                    if detail_info.get("competences_requises"):
                        competences_requises.extend(detail_info["competences_requises"])
                    if detail_info.get("competences_souhaitees"):
                        competences_souhaitees.extend(detail_info["competences_souhaitees"])
            except Exception as e:
                print(f"   ⚠️ Impossible d'extraire les détails depuis la page: {e}")
            
            # Dédupliquer
            competences_requises = list(dict.fromkeys(competences_requises))[:20]
            competences_souhaitees = list(dict.fromkeys(competences_souhaitees))[:10]
            
            return {
                "titre": titre,
                "entreprise": entreprise[:200] if entreprise else None,
                "description": description[:2000] if description else "Description non disponible",
                "localisation": localisation,
                "ville": ville,
                "type_contrat": type_contrat,
                "salaire": salaire,
                "url_source": url_source,
                "source_site": self.source_site,
                "date_publication": date_publication,
                "competences_requises": competences_requises[:20],
                "competences_souhaitees": competences_souhaitees[:10],
            }
        
        except Exception as e:
            print(f"   ⚠️ Erreur dans parse_offer: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _extract_from_detail_page(self, url: str) -> Optional[Dict]:
        """Extraire les informations depuis la page de détail"""
        try:
            driver = self._get_driver()
            driver.get(url)
            time.sleep(2)
            
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            
            result = {}
            
            # Entreprise, Type de contrat, Salaire - dans <ul class="list-details"> > <li>
            list_details = soup.find("ul", class_="list-details")
            if list_details:
                li_elements = list_details.find_all("li")
                for li in li_elements:
                    text = li.get_text(strip=True)
                    h3 = li.find("h3")
                    if h3:
                        h3_text = h3.get_text(strip=True)
                        if "Société:" in text:
                            result["entreprise"] = h3_text[:200]
                        elif "Type de contrat:" in text:
                            result["type_contrat"] = h3_text
                        elif "Salaire:" in text:
                            result["salaire"] = h3_text[:100]
            
            # Description complète - dans <div class="the-content">
            the_content = soup.find("div", class_="the-content")
            if the_content:
                description_parts = []
                all_text_for_skills = []
                
                # Poste à occuper
                poste_h3 = the_content.find("h3", string=re.compile(r"Poste à occuper", re.I))
                if poste_h3:
                    poste_div = poste_h3.find_next_sibling("div")
                    if poste_div:
                        poste_text = poste_div.get_text(separator="\n", strip=True)
                        if poste_text:
                            description_parts.append(f"Poste à occuper:\n{poste_text}")
                            all_text_for_skills.append(poste_text)
                
                # Profil recherché
                profil_h3 = the_content.find("h3", string=re.compile(r"Profil recherché", re.I))
                if profil_h3:
                    profil_div = profil_h3.find_next_sibling("div")
                    if profil_div:
                        profil_text = profil_div.get_text(separator="\n", strip=True)
                        if profil_text:
                            description_parts.append(f"Profil recherché:\n{profil_text}")
                            all_text_for_skills.append(profil_text)
                
                # Secteur d'activité
                secteur_h3 = the_content.find("h3", string=re.compile(r"Secteur.*activité", re.I))
                if secteur_h3:
                    secteur_div = secteur_h3.find_next_sibling("div")
                    if secteur_div:
                        secteur_text = secteur_div.get_text(strip=True)
                        if secteur_text:
                            description_parts.append(f"Secteur d'activité: {secteur_text}")
                
                # Métier
                metier_h3 = the_content.find("h3", string=re.compile(r"Métier", re.I))
                if metier_h3:
                    metier_div = metier_h3.find_next_sibling("div")
                    if metier_div:
                        metier_text = metier_div.get_text(strip=True)
                        if metier_text:
                            description_parts.append(f"Métier: {metier_text}")
                
                if description_parts:
                    result["description"] = "\n\n".join(description_parts)
                
                # Extraire les compétences depuis tout le texte
                if all_text_for_skills:
                    full_text = " ".join(all_text_for_skills)
                    skills_result = self.skills_loader.search_skills(full_text, threshold=85)
                    result["competences_requises"] = skills_result.get('technical', [])
                    result["competences_souhaitees"] = skills_result.get('soft', [])
            
            return result if result else None
        
        except Exception as e:
            return None
    
    def _parse_date(self, date_text: str) -> Optional[date]:
        """Parser une date relative m-job.ma (ex: "2 mois avant")"""
        try:
            today = date.today()
            date_text_lower = date_text.lower()
            
            patterns = [
                (r"(\d+)\s+jour", "days"),
                (r"(\d+)\s+jours", "days"),
                (r"(\d+)\s+semaine", "weeks"),
                (r"(\d+)\s+semaines", "weeks"),
                (r"(\d+)\s+mois", "months"),
                (r"aujourd'hui", "today"),
                (r"hier", "yesterday"),
            ]
            
            for pattern, unit in patterns:
                match = re.search(pattern, date_text_lower)
                if match:
                    if unit == "today":
                        return today
                    elif unit == "yesterday":
                        return today - timedelta(days=1)
                    else:
                        value = int(match.group(1))
                        if unit == "days":
                            return today - timedelta(days=value)
                        elif unit == "weeks":
                            return today - timedelta(weeks=value)
                        elif unit == "months":
                            return today - timedelta(days=value * 30)
            
            return None
        except Exception as e:
            return None
    
    def save_to_db(self, offers: List[Dict], db: Session) -> int:
        """Sauvegarder les offres en base de données"""
        saved_count = 0
        updated_count = 0
        error_count = 0
        
        for offer_data in offers:
            try:
                url_source = offer_data.get("url_source")
                if not url_source:
                    continue
                
                existing = db.query(ScrapedOffer).filter(
                    ScrapedOffer.url_source == url_source
                ).first()
                
                if existing:
                    for key, value in offer_data.items():
                        if hasattr(existing, key) and key != "id":
                            try:
                                setattr(existing, key, value)
                            except Exception as attr_error:
                                pass
                    existing.date_scraping = datetime.utcnow()
                    existing.est_active = True
                    updated_count += 1
                else:
                    try:
                        new_offer = ScrapedOffer(**offer_data)
                        db.add(new_offer)
                        saved_count += 1
                    except Exception as insert_error:
                        db.rollback()
                        existing = db.query(ScrapedOffer).filter(
                            ScrapedOffer.url_source == url_source
                        ).first()
                        if existing:
                            for key, value in offer_data.items():
                                if hasattr(existing, key) and key != "id":
                                    try:
                                        setattr(existing, key, value)
                                    except Exception:
                                        pass
                            existing.date_scraping = datetime.utcnow()
                            existing.est_active = True
                            updated_count += 1
                        else:
                            error_msg = str(insert_error)
                            if "UniqueViolation" in error_msg or "unique constraint" in error_msg.lower():
                                updated_count += 1
                            else:
                                error_count += 1
                        continue
            
            except Exception as e:
                error_msg = str(e)
                if "UniqueViolation" in error_msg or "unique constraint" in error_msg.lower():
                    updated_count += 1
                else:
                    error_count += 1
                try:
                    db.rollback()
                except:
                    pass
                continue
        
        try:
            db.commit()
            print(f"✅ {saved_count} nouvelles offres sauvegardées, {updated_count} offres mises à jour")
            if error_count > 0:
                print(f"   ⚠️ {error_count} offres n'ont pas pu être sauvegardées")
        except Exception as e:
            error_msg = str(e)
            if "UniqueViolation" in error_msg or "unique constraint" in error_msg.lower():
                print(f"⚠️ Erreur de contrainte unique au commit, rollback et réessai...")
                db.rollback()
                return self._save_offers_individually(offers, db)
            else:
                print(f"❌ Erreur lors du commit: {error_msg[:200]}")
                import traceback
                traceback.print_exc()
                db.rollback()
                return 0
        
        return saved_count + updated_count
    
    def _save_offers_individually(self, offers: List[Dict], db: Session) -> int:
        """Sauvegarder les offres une par une pour éviter les problèmes de contrainte unique"""
        saved_count = 0
        updated_count = 0
        
        for offer_data in offers:
            try:
                url_source = offer_data.get("url_source")
                if not url_source:
                    continue
                
                existing = db.query(ScrapedOffer).filter(
                    ScrapedOffer.url_source == url_source
                ).first()
                
                if existing:
                    for key, value in offer_data.items():
                        if hasattr(existing, key) and key != "id":
                            setattr(existing, key, value)
                    existing.date_scraping = datetime.utcnow()
                    existing.est_active = True
                    updated_count += 1
                else:
                    new_offer = ScrapedOffer(**offer_data)
                    db.add(new_offer)
                    saved_count += 1
                
                db.commit()
                
            except Exception as e:
                error_msg = str(e)
                if "UniqueViolation" in error_msg or "unique constraint" in error_msg.lower():
                    db.rollback()
                    existing = db.query(ScrapedOffer).filter(
                        ScrapedOffer.url_source == url_source
                    ).first()
                    if existing:
                        for key, value in offer_data.items():
                            if hasattr(existing, key) and key != "id":
                                setattr(existing, key, value)
                        existing.date_scraping = datetime.utcnow()
                        existing.est_active = True
                        db.commit()
                        updated_count += 1
                else:
                    db.rollback()
                    continue
        
        print(f"✅ {saved_count} nouvelles offres sauvegardées, {updated_count} offres mises à jour")
        return saved_count + updated_count
    
    def close(self):
        """Fermer le driver Selenium"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __del__(self):
        """Nettoyage à la destruction de l'objet"""
        self.close()

