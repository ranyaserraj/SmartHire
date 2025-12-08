"""
Scraper pour Rekrute.com - Offres d'emploi au Maroc
Utilise Selenium pour gérer le chargement JavaScript (AngularJS)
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


class RekruteScraper(BaseScraper):
    """Scraper pour Rekrute.com - Utilise Selenium pour JavaScript"""
    
    def __init__(self):
        super().__init__()
        self.source_site = "rekrute"
        self.base_url = "https://www.rekrute.com"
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
                # Options pour headless (sans interface graphique)
                chrome_options.add_argument("--headless")  # Commenter pour voir le navigateur
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                chrome_options.add_experimental_option('useAutomationExtension', False)
                chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
                
                print("   📥 Téléchargement/installation du ChromeDriver...")
                sys.stdout.flush()
                
                # Utiliser webdriver-manager pour gérer automatiquement le driver
                service = Service(ChromeDriverManager().install())
                
                print("   🚀 Création de l'instance Chrome...")
                sys.stdout.flush()
                
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                
                # Masquer les signes d'automatisation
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
        Scrape les offres d'emploi depuis Rekrute.com
        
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
            
            # Construire l'URL
            if location:
                # Format: https://www.rekrute.com/offres-emploi-{location}.html
                location_slug = location.lower().replace(" ", "-")
                url = f"{self.base_url}/offres-emploi-{location_slug}.html"
            else:
                url = f"{self.base_url}/offres.html"
            
            print(f"   📋 Étape 2: Chargement de {url}...")
            sys.stdout.flush()
            
            try:
                driver.set_page_load_timeout(30)  # Timeout de 30 secondes pour le chargement de la page
                driver.get(url)
                print(f"   ✅ Page chargée")
                sys.stdout.flush()
            except Exception as e:
                print(f"   ❌ Erreur lors du chargement de la page: {e}")
                sys.stdout.flush()
                raise
            
            # Attendre que les offres se chargent (JavaScript/AngularJS)
            print(f"   📋 Étape 3: Attente du chargement des offres (JavaScript/AngularJS)...")
            sys.stdout.flush()
            
            wait = WebDriverWait(driver, 20)
            
            # Attendre que la liste des offres soit présente
            # Sélecteur: ul#post-data.job-list
            try:
                print(f"   ⏳ Attente de l'élément ul#post-data.job-list...")
                sys.stdout.flush()
                wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "ul#post-data.job-list"))
                )
                print(f"   ✅ Élément trouvé")
                sys.stdout.flush()
            except Exception as e:
                print(f"   ⚠️ Timeout ou erreur lors de l'attente de l'élément: {e}")
                print(f"   🔍 Tentative de récupération du contenu de la page...")
                sys.stdout.flush()
                # Continuer quand même, peut-être que les offres sont là
            
            # Attendre un peu plus pour que toutes les offres se chargent
            time.sleep(3)
            
            # Obtenir le HTML après chargement JavaScript
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            
            # Trouver toutes les offres
            # Structure: ul#post-data > li.post-id
            offer_cards = soup.find_all("li", class_="post-id")
            
            print(f"📋 {len(offer_cards)} offres trouvées sur la page")
            
            for i, card in enumerate(offer_cards):
                if len(offers) >= max_offers:
                    break
                
                try:
                    print(f"   🔍 Traitement de l'offre {i+1}/{min(len(offer_cards), max_offers)}...")
                    offer = self.parse_offer(card)
                    if offer:
                        offers.append(offer)
                except Exception as e:
                    print(f"   ⚠️ Erreur lors du parsing de l'offre {i+1}: {e}")
                    continue
            
            # Gérer la pagination si nécessaire
            page = 1
            max_pages = 5  # Limiter à 5 pages pour éviter de surcharger
            
            while len(offers) < max_offers and page < max_pages:
                # Chercher le lien "Suivant" ou la pagination
                next_link = None
                
                # Méthode 1: Chercher le lien avec "p=" (pagination)
                pagination_links = soup.find_all("a", href=re.compile(r"p=\d+", re.I))
                for link in pagination_links:
                    href = link.get("href", "")
                    # Extraire le numéro de page
                    page_match = re.search(r"p=(\d+)", href)
                    if page_match:
                        next_page_num = int(page_match.group(1))
                        if next_page_num == page + 1:
                            next_link = link
                            break
                
                # Méthode 2: Chercher le lien "Suivant"
                if not next_link:
                    next_link = soup.find("a", string=re.compile(r"suivant|next", re.I))
                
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
                        next_url = f"{base_url}&p={page + 1}"
                    else:
                        next_url = f"{base_url}?p={page + 1}"
                
                page += 1
                print(f"   📄 Passage à la page {page}...")
                
                try:
                    # Charger la page suivante
                    driver.get(next_url)
                    time.sleep(3)  # Attendre le chargement
                    
                    # Obtenir le HTML
                    page_source = driver.page_source
                    soup = BeautifulSoup(page_source, "html.parser")
                    
                    # Trouver toutes les offres de cette page
                    offer_cards = soup.find_all("li", class_="post-id")
                    print(f"📋 {len(offer_cards)} offres trouvées sur la page {page}")
                    
                    for i, card in enumerate(offer_cards):
                        if len(offers) >= max_offers:
                            break
                        
                        try:
                            print(f"   🔍 Traitement de l'offre {len(offers)+1}/{max_offers} (page {page})...")
                            offer = self.parse_offer(card)
                            if offer:
                                offers.append(offer)
                        except Exception as e:
                            print(f"   ⚠️ Erreur lors du parsing de l'offre: {e}")
                            continue
                
                except Exception as e:
                    print(f"   ⚠️ Erreur lors du chargement de la page {page}: {e}")
                    break
        
        except Exception as e:
            print(f"❌ Erreur lors du scraping Rekrute: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Ne pas fermer le driver ici, on peut le réutiliser
            pass
        
        print(f"✅ {len(offers)} offres scrapées depuis Rekrute")
        return offers
    
    def parse_offer(self, card) -> Optional[Dict]:
        """
        Parse une carte d'offre Rekrute
        
        Structure observée:
        <li class="post-id" id="176378">
          <div>
            <div class="col-sm-10 col-xs-12">
              <div class="section">
                <h2>
                  <a class="titreJob" href="/offre-emploi-...">Titre</a>
                </h2>
                ...
              </div>
            </div>
          </div>
        </li>
        """
        try:
            # Titre et URL - dans <a class="titreJob">
            title_link = card.find("a", class_="titreJob")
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
            
            # Extraire la ville depuis le titre ou l'URL
            # Format observé: "Titre | Casablanca (Maroc)"
            ville = None
            if "|" in titre:
                parts = titre.split("|")
                if len(parts) > 1:
                    location_part = parts[-1].strip()
                    # Extraire la ville (avant les parenthèses)
                    ville_match = re.search(r"^([^(]+)", location_part)
                    if ville_match:
                        ville = ville_match.group(1).strip()
            
            # Si pas trouvé dans le titre, chercher dans l'URL
            if not ville:
                ville_match = re.search(r"-(casablanca|rabat|tanger|marrakech|agadir|fes|meknes|oujda|tetouan|tanger|sale|kenitra|safi|el-jadida|nador|taza|khouribga|beni-mellal|errachidia|taroudant|larache|ksar-el-kebir|guelmim|berkane|taourirt|fquih-ben-salah|sidi-slimane|youssoufia|tiflet|sidi-kacem|azrou|midelt|ouarzazate|tiznit|sidi-ifni|guercif|jorf-el-melh|tan-tan|sidi-bennour|fes|meknes|oujda|tetouan|tanger|sale|kenitra|safi|el-jadida|nador|taza|khouribga|beni-mellal|errachidia|taroudant|larache|ksar-el-kebir|guelmim|berkane|taourirt|fquih-ben-salah|sidi-slimane|youssoufia|tiflet|sidi-kacem|azrou|midelt|ouarzazate|tiznit|sidi-ifni|guercif|jorf-el-melh|tan-tan|sidi-bennour)-", url_relative.lower())
                if ville_match:
                    ville = ville_match.group(1).replace("-", " ").title()
            
            # Entreprise - PRIORITÉ: chercher dans l'image avec class="photo"
            # Structure: <div class="col-sm-2"> > <a> > <img class="photo" alt="Nom Entreprise" title="Nom Entreprise">
            entreprise = None
            
            # Méthode 1: Chercher l'image avec class="photo" dans col-sm-2
            col_sm_2 = card.find("div", class_="col-sm-2")
            if col_sm_2:
                img = col_sm_2.find("img", class_="photo")
                if img:
                    # Extraire depuis alt ou title
                    entreprise = img.get("alt") or img.get("title")
                    if entreprise:
                        entreprise = entreprise.strip()[:200]  # Limiter à 200 caractères
            
            # Méthode 1b: Si pas trouvé, chercher dans la page de détail
            if not entreprise:
                try:
                    detail_entreprise = self._extract_company_from_detail_page(url_source)
                    if detail_entreprise:
                        entreprise = detail_entreprise[:200]
                except Exception as e:
                    pass  # Ignorer les erreurs, continuer avec les autres méthodes
            
            # Méthode 2: Si pas trouvé, chercher dans le premier div.info (avec icône industry)
            if not entreprise:
                info_divs = card.find_all("div", class_="info")
                for info_div in info_divs:
                    # Chercher l'icône fa-industry qui indique l'entreprise
                    industry_icon = info_div.find("i", class_=re.compile(r"fa-industry|fa-building|fa-briefcase", re.I))
                    if industry_icon:
                        # L'entreprise est dans le span suivant l'icône
                        span = info_div.find("span")
                        if span:
                            entreprise_text = span.get_text(strip=True)
                            # Vérifier que ce n'est pas une description longue (l'entreprise est généralement courte, max 100 caractères)
                            # Exclure les descriptions qui commencent par "Acteur", "construit", "programmes", "Leader", "Dans le cadre", etc.
                            if (len(entreprise_text) <= 100 and 
                                not re.search(r"Acteur|construit|programmes|Leader|Dans le cadre|est créé|Spécialisée|fourniture|filiales|En tant que|votre principale mission", entreprise_text, re.I) and
                                not re.search(r"\.\.\.|\.\.\.\.", entreprise_text)):  # Exclure les textes tronqués
                                entreprise = entreprise_text[:200]  # Limiter à 200 caractères
                                break
            
            # Méthode 3: Si pas trouvé, chercher dans le premier div.info qui contient du texte court (sans icône)
            if not entreprise:
                info_divs = card.find_all("div", class_="info")
                for info_div in info_divs:
                    # Ignorer les divs avec icônes (ce sont des descriptions)
                    if info_div.find("i"):
                        continue
                    text = info_div.get_text(strip=True)
                    # L'entreprise est souvent dans un div.info court (sans dates, sans description longue)
                    if text and 3 <= len(text) <= 100:
                        # Vérifier que ce n'est pas une date, description ou autre
                        if (not re.search(r"\d{2}/\d{2}/\d{4}|Publication|Postes proposés|Secteur|Fonction|Expérience|Niveau|Acteur|construit|programmes|Leader|Dans le cadre|est créé|Spécialisée|fourniture|filiales|En tant que|votre principale mission", text, re.I) and
                            not re.search(r"\.\.\.|\.\.\.\.", text)):  # Exclure les textes tronqués
                            entreprise = text[:200]  # Limiter à 200 caractères
                            break
            
            # Méthode 4: Si toujours pas trouvé, essayer d'extraire depuis le titre (ex: "Eca recrute" -> "ECA")
            if not entreprise:
                # Chercher des patterns comme "X recrute" ou "X recherche"
                titre_match = re.search(r"^([A-Z][a-zA-Z\s&]+?)\s+(recrute|recherche|recrutement)", titre, re.I)
                if titre_match:
                    entreprise = titre_match.group(1).strip()[:200]
            
            # Localisation complète
            localisation = ville if ville else None
            if ville and "Maroc" not in str(localisation):
                localisation = f"{ville}, Maroc"
            
            # Description - chercher dans le span avec style color: #5b5b5b dans div.info
            description = ""
            
            # Obtenir les divs info pour la description (si pas déjà fait)
            if not entreprise or 'info_divs' not in locals():
                info_divs = card.find_all("div", class_="info")
            
            # Méthode 1: Chercher le span avec la description (avec icône binoculars)
            for info_div in info_divs:
                binoculars_icon = info_div.find("i", class_=re.compile(r"fa-binoculars|fa-eye|fa-search", re.I))
                if binoculars_icon:
                    span = info_div.find("span")
                    if span:
                        description = span.get_text(strip=True)
                        break
            
            # Méthode 2: Chercher dans tous les spans avec style color: #5b5b5b
            if not description:
                spans = card.find_all("span", style=re.compile(r"color:\s*#5b5b5b", re.I))
                for span in spans:
                    text = span.get_text(strip=True)
                    # Prendre le span avec le texte le plus long (description)
                    if len(text) > len(description) and len(text) > 100:
                        description = text
            
            # Méthode 3: Chercher dans les divs avec classe description
            if not description or len(description) < 50:
                desc_elem = (
                    card.find("div", class_=re.compile(r"description|summary|resume|detail", re.I)) or
                    card.find("p", class_=re.compile(r"description|summary", re.I))
                )
                if desc_elem:
                    description = desc_elem.get_text(strip=True)
            
            # Méthode 4: Si description trop courte ou manquante, extraire depuis la page de détail
            if not description or len(description) < 100:
                try:
                    detail_description = self._extract_job_description_from_detail_page(url_source)
                    if detail_description and len(detail_description) > len(description):
                        description = detail_description
                except Exception as e:
                    pass  # Ignorer les erreurs, continuer avec la description de la carte
            
            # Date de publication - chercher <em class="date">
            # Format: "Publication : du 08/12/2025 au 21/12/2025 | Postes proposés: 5"
            date_publication = None
            date_elem = card.find("em", class_="date")
            if date_elem:
                date_text = date_elem.get_text(strip=True)
                # Extraire la date de début (première date)
                date_match = re.search(r"du\s+(\d{2}/\d{2}/\d{4})", date_text)
                if date_match:
                    date_str = date_match.group(1)
                    try:
                        # Parser la date DD/MM/YYYY
                        day, month, year = date_str.split("/")
                        date_publication = date(int(year), int(month), int(day))
                    except Exception as e:
                        print(f"   ⚠️ Erreur parsing date: {e}")
                
                # Si pas trouvé, essayer format alternatif
                if not date_match:
                    date_match = re.search(r"(\d{2}/\d{2}/\d{4})", date_text)
                    if date_match:
                        date_str = date_match.group(1)
                        try:
                            day, month, year = date_str.split("/")
                            date_publication = date(int(year), int(month), int(day))
                        except:
                            pass
                
                # Si toujours pas trouvé, utiliser le parser de date relative
                if not date_publication:
                    date_publication = self._parse_date(date_text)
            
            # Type de contrat - chercher dans les <li> avec "Type de contrat proposé"
            type_contrat = None
            
            # Chercher dans les ul > li qui contiennent "Type de contrat"
            ul_elements = card.find_all("ul")
            for ul in ul_elements:
                li_elements = ul.find_all("li")
                for li in li_elements:
                    li_text = li.get_text(strip=True)
                    if "Type de contrat" in li_text or "Type de contrat proposé" in li_text:
                        # Chercher le lien CDI, CDD, etc.
                        link = li.find("a")
                        if link:
                            contrat_text = link.get_text(strip=True)
                            if contrat_text:
                                type_contrat = contrat_text
                                break
                        # Ou chercher directement dans le texte
                        elif "CDI" in li_text:
                            type_contrat = "CDI"
                        elif "CDD" in li_text:
                            type_contrat = "CDD"
                        elif "Stage" in li_text:
                            type_contrat = "Stage"
                        elif "Freelance" in li_text:
                            type_contrat = "Freelance"
                        break
                if type_contrat:
                    break
            
            # Si pas trouvé, chercher dans la description
            if not type_contrat and description:
                contrat_patterns = {
                    "CDI": r"\bCDI\b",
                    "CDD": r"\bCDD\b",
                    "Stage": r"\b(Stage|Stagiaire)\b",
                    "Freelance": r"\b(Freelance|Indépendant)\b",
                    "Temps partiel": r"\b(Temps partiel|Part-time)\b",
                }
                for contrat_type, pattern in contrat_patterns.items():
                    if re.search(pattern, description, re.I):
                        type_contrat = contrat_type
                        break
            
            # Extraire les compétences de la description ET de la page de détail
            competences_requises = []
            competences_souhaitees = []
            
            # Méthode 1: Extraire depuis la description de la carte
            if description:
                skills_result = self.skills_loader.search_skills(description, threshold=85)
                competences_requises.extend(skills_result.get('technical', []))
                competences_souhaitees.extend(skills_result.get('soft', []))
            
            # Méthode 2: Visiter la page de détail pour extraire les compétences listées
            try:
                detail_competences = self._extract_skills_from_detail_page(url_source)
                if detail_competences:
                    competences_requises.extend(detail_competences.get('technical', []))
                    competences_souhaitees.extend(detail_competences.get('soft', []))
            except Exception as e:
                print(f"   ⚠️ Impossible d'extraire les compétences depuis la page de détail: {e}")
            
            # Dédupliquer et limiter
            competences_requises = list(dict.fromkeys(competences_requises))[:20]  # Garder l'ordre, limiter à 20
            competences_souhaitees = list(dict.fromkeys(competences_souhaitees))[:10]  # Garder l'ordre, limiter à 10
            
            return {
                "titre": titre,
                "entreprise": entreprise[:200] if entreprise else None,  # Limiter à 200 caractères
                "description": description[:2000] if description else "Description non disponible",
                "localisation": localisation,
                "ville": ville,
                "type_contrat": type_contrat,
                "salaire": None,  # À extraire si disponible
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
    
    def _extract_company_from_detail_page(self, url: str) -> Optional[str]:
        """
        Extraire le nom de l'entreprise depuis la page de détail
        
        Structure observée:
        <div id="recruiterDescription" class="col-md-12 blc">
          <h2>Entreprise :</h2>
          <p>
            <strong>Nom Entreprise</strong>
            ...
          </p>
        </div>
        
        Returns:
            Nom de l'entreprise ou None
        """
        try:
            driver = self._get_driver()
            
            # Visiter la page de détail
            driver.get(url)
            time.sleep(1)  # Attendre le chargement
            
            # Obtenir le HTML
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            
            # Chercher la section "Entreprise :"
            recruiter_div = soup.find("div", id="recruiterDescription")
            if recruiter_div:
                # Chercher <h2>Entreprise :</h2>
                h2 = recruiter_div.find("h2", string=re.compile(r"Entreprise\s*:", re.I))
                if h2:
                    # Chercher le <strong> suivant dans le <p>
                    p = h2.find_next("p")
                    if p:
                        strong = p.find("strong")
                        if strong:
                            entreprise = strong.get_text(strip=True)
                            if entreprise and len(entreprise) <= 200:
                                return entreprise
            
            return None
        
        except Exception as e:
            return None
    
    def _extract_job_description_from_detail_page(self, url: str) -> Optional[str]:
        """
        Extraire la description complète du poste depuis la page de détail
        
        Structure observée:
        <div class="col-md-12 blc">
          <h2>Poste :</h2>
          <p>Description du poste...</p>
          <p><strong>Missions principales</strong></p>
          <ul>
            <li>Mission 1</li>
            <li>Mission 2</li>
            ...
          </ul>
        </div>
        
        Returns:
            Description complète du poste ou None
        """
        try:
            driver = self._get_driver()
            
            # Visiter la page de détail
            driver.get(url)
            time.sleep(1)  # Attendre le chargement
            
            # Obtenir le HTML
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            
            # Chercher toutes les sections avec <h2>Poste :</h2>
            all_sections = soup.find_all("div", class_="col-md-12 blc")
            description_parts = []
            
            for section in all_sections:
                h2 = section.find("h2")
                if h2 and "Poste" in h2.get_text():
                    # Extraire tous les paragraphes après le h2
                    current = h2.next_sibling
                    while current:
                        if hasattr(current, 'name'):
                            if current.name == 'p':
                                text = current.get_text(strip=True)
                                if text and text not in description_parts:
                                    description_parts.append(text)
                            elif current.name == 'ul':
                                # Extraire toutes les missions de la liste
                                li_elements = current.find_all("li")
                                for li in li_elements:
                                    mission = li.get_text(strip=True)
                                    if mission:
                                        description_parts.append(f"• {mission}")
                            elif current.name == 'h2' or current.name == 'h3':
                                # Arrêter si on rencontre un autre titre
                                break
                        current = current.next_sibling if hasattr(current, 'next_sibling') else None
                    
                    # Si on a trouvé des éléments, on s'arrête
                    if description_parts:
                        break
            
            # Si pas trouvé avec cette méthode, chercher directement les divs avec "Poste :"
            if not description_parts:
                for section in all_sections:
                    h2 = section.find("h2", string=re.compile(r"Poste\s*:", re.I))
                    if h2:
                        # Prendre tout le contenu de la section
                        content = section.get_text(separator="\n", strip=True)
                        # Nettoyer et extraire la partie après "Poste :"
                        lines = content.split("\n")
                        start_collecting = False
                        collected_lines = []
                        for line in lines:
                            if "Poste" in line and ":" in line:
                                start_collecting = True
                                # Prendre la partie après "Poste :"
                                if ":" in line:
                                    after_colon = line.split(":", 1)[1].strip()
                                    if after_colon:
                                        collected_lines.append(after_colon)
                                continue
                            if start_collecting:
                                # Arrêter si on rencontre un autre titre
                                if re.match(r"^(Entreprise|Profil|Compétences|Formation|Expérience|Salaire|Localisation)", line, re.I):
                                    break
                                if line:
                                    collected_lines.append(line)
                        
                        if collected_lines:
                            description_parts = collected_lines
                            break
            
            if description_parts:
                # Joindre toutes les parties avec des retours à la ligne
                full_description = "\n".join(description_parts)
                # Nettoyer les espaces multiples
                full_description = re.sub(r'\s+', ' ', full_description).strip()
                return full_description if len(full_description) > 50 else None
            
            return None
        
        except Exception as e:
            return None
    
    def _extract_skills_from_detail_page(self, url: str) -> Dict[str, List[str]]:
        """
        Visiter la page de détail de l'offre pour extraire les compétences listées
        
        Structure observée:
        - <span class="tagSkills"> pour les soft skills
        - <strong>Qualifications</strong> suivi de <ul><li> pour les compétences techniques
        
        Returns:
            Dictionnaire avec 'technical' et 'soft' skills
        """
        competences_requises = []
        competences_souhaitees = []
        
        try:
            driver = self._get_driver()
            
            # Visiter la page de détail
            driver.get(url)
            time.sleep(2)  # Attendre le chargement
            
            # Obtenir le HTML
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            
            # 1. Extraire les soft skills depuis <span class="tagSkills">
            tag_skills = soup.find_all("span", class_="tagSkills")
            for tag in tag_skills:
                skill_text = tag.get_text(strip=True)
                if skill_text:
                    # Chercher dans le dataset
                    skills_result = self.skills_loader.search_skills(skill_text, threshold=90)
                    competences_souhaitees.extend(skills_result.get('soft', []))
                    # Si pas trouvé comme soft skill, essayer technical
                    if not skills_result.get('soft'):
                        competences_requises.extend(skills_result.get('technical', []))
            
            # 2. Extraire les compétences techniques depuis la section "Qualifications"
            # Chercher <strong>Qualifications</strong> suivi de <ul>
            qualifications_strong = soup.find("strong", string=re.compile(r"Qualifications", re.I))
            if qualifications_strong:
                # Trouver le <ul> suivant
                ul = qualifications_strong.find_next("ul")
                if ul:
                    # Extraire tous les <li>
                    li_elements = ul.find_all("li")
                    qualifications_text = " ".join([li.get_text(strip=True) for li in li_elements])
                    
                    # Extraire les compétences depuis ce texte
                    if qualifications_text:
                        skills_result = self.skills_loader.search_skills(qualifications_text, threshold=85)
                        competences_requises.extend(skills_result.get('technical', []))
                        competences_souhaitees.extend(skills_result.get('soft', []))
            
            # 3. Extraire depuis la section "Profil recherché :" si disponible
            # Structure: <h2>Profil recherché :</h2> suivi de <p> avec compétences listées (avec <br> et points)
            profil_h2 = soup.find("h2", string=re.compile(r"Profil recherché\s*:", re.I))
            if not profil_h2:
                # Essayer aussi sans les deux-points
                profil_h2 = soup.find("h2", string=re.compile(r"Profil recherché", re.I))
            
            if profil_h2:
                # Trouver la section parent (div.col-md-12.blc)
                section = profil_h2.find_parent("div", class_="col-md-12 blc")
                if not section:
                    section = profil_h2.find_parent("div")
                
                profil_text = ""
                if section:
                    # Extraire tous les paragraphes <p> qui suivent le h2
                    current = profil_h2.next_sibling
                    while current:
                        if hasattr(current, 'name'):
                            if current.name == 'p':
                                # Extraire le texte du paragraphe
                                p_text = current.get_text(separator=" ", strip=True)
                                if p_text:
                                    profil_text += " " + p_text
                            elif current.name == 'ul':
                                # Extraire les éléments de liste
                                li_elements = current.find_all("li")
                                for li in li_elements:
                                    li_text = li.get_text(strip=True)
                                    if li_text:
                                        profil_text += " " + li_text
                            elif current.name == 'h2' or current.name == 'h3':
                                # Arrêter si on rencontre un autre titre
                                break
                        current = current.next_sibling if hasattr(current, 'next_sibling') else None
                    
                    # Si pas de contenu trouvé avec next_sibling, prendre tout le contenu de la section
                    if not profil_text.strip():
                        # Prendre tout le texte de la section après le h2
                        section_text = section.get_text(separator="\n", strip=True)
                        lines = section_text.split("\n")
                        start_collecting = False
                        collected_lines = []
                        for line in lines:
                            if "Profil recherché" in line and ":" in line:
                                start_collecting = True
                                # Prendre la partie après "Profil recherché :"
                                if ":" in line:
                                    after_colon = line.split(":", 1)[1].strip()
                                    if after_colon:
                                        collected_lines.append(after_colon)
                                continue
                            if start_collecting:
                                # Arrêter si on rencontre un autre titre
                                if re.match(r"^(Poste|Entreprise|Compétences|Formation|Expérience|Salaire|Localisation)", line, re.I):
                                    break
                                if line and line.strip():
                                    collected_lines.append(line.strip())
                        
                        if collected_lines:
                            profil_text = " ".join(collected_lines)
                
                # Si toujours pas de texte, utiliser next_siblings comme fallback
                if not profil_text.strip():
                    for sibling in profil_h2.next_siblings:
                        if hasattr(sibling, 'name') and sibling.name == "h2":
                            break
                        if hasattr(sibling, "get_text"):
                            sibling_text = sibling.get_text(strip=True)
                            if sibling_text:
                                profil_text += " " + sibling_text
                
                if profil_text.strip():
                    # Extraire les compétences depuis le texte du profil recherché
                    skills_result = self.skills_loader.search_skills(profil_text, threshold=85)
                    competences_requises.extend(skills_result.get('technical', []))
                    competences_souhaitees.extend(skills_result.get('soft', []))
            
            # Dédupliquer
            competences_requises = list(dict.fromkeys(competences_requises))
            competences_souhaitees = list(dict.fromkeys(competences_souhaitees))
            
            return {
                'technical': competences_requises,
                'soft': competences_souhaitees
            }
        
        except Exception as e:
            print(f"   ⚠️ Erreur lors de l'extraction des compétences depuis la page de détail: {e}")
            return {'technical': [], 'soft': []}
    
    def _parse_date(self, date_text: str) -> Optional[date]:
        """Parser une date relative Rekrute (ex: "Il y a 2 jours")"""
        try:
            today = date.today()
            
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
                    print(f"   ⚠️ Offre sans URL, ignorée")
                    error_count += 1
                    continue
                
                # Vérifier si l'offre existe déjà (par URL) - avec expire_on_commit pour éviter le cache
                existing = db.query(ScrapedOffer).filter(
                    ScrapedOffer.url_source == url_source
                ).first()
                
                if existing:
                    # Mettre à jour l'offre existante
                    for key, value in offer_data.items():
                        if hasattr(existing, key) and key != "id":  # Ne pas modifier l'ID
                            try:
                                setattr(existing, key, value)
                            except Exception as attr_error:
                                print(f"   ⚠️ Erreur lors de la mise à jour du champ {key}: {attr_error}")
                    existing.date_scraping = datetime.utcnow()
                    existing.est_active = True
                    updated_count += 1
                else:
                    # Créer une nouvelle offre
                    try:
                        new_offer = ScrapedOffer(**offer_data)
                        db.add(new_offer)
                        saved_count += 1
                    except Exception as insert_error:
                        # Si l'insertion échoue (contrainte unique), essayer de mettre à jour
                        db.rollback()
                        # Réessayer de trouver l'offre (peut-être créée entre-temps par un autre processus)
                        existing = db.query(ScrapedOffer).filter(
                            ScrapedOffer.url_source == url_source
                        ).first()
                        if existing:
                            # Mettre à jour l'offre existante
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
                            # Si toujours pas trouvé, c'est une vraie erreur
                            error_msg = str(insert_error)
                            if "UniqueViolation" in error_msg or "unique constraint" in error_msg.lower():
                                # C'est une contrainte unique, on ignore (l'offre existe déjà)
                                updated_count += 1
                            else:
                                print(f"   ⚠️ Erreur lors de la sauvegarde de {url_source[:50]}...: {error_msg[:100]}")
                                error_count += 1
                        continue
            
            except Exception as e:
                error_msg = str(e)
                if "UniqueViolation" in error_msg or "unique constraint" in error_msg.lower():
                    # C'est une contrainte unique, on ignore (l'offre existe déjà)
                    updated_count += 1
                else:
                    print(f"   ⚠️ Erreur lors de la sauvegarde: {error_msg[:100]}")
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
                # Si c'est une contrainte unique au commit, faire un rollback et réessayer individuellement
                print(f"⚠️ Erreur de contrainte unique au commit, rollback et réessai...")
                db.rollback()
                # Réessayer avec une approche plus sûre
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
                
                # Commit après chaque offre pour éviter les problèmes
                db.commit()
                
            except Exception as e:
                error_msg = str(e)
                if "UniqueViolation" in error_msg or "unique constraint" in error_msg.lower():
                    # L'offre existe déjà, mettre à jour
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
