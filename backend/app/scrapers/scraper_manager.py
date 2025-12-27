"""
Gestionnaire de scrapers - Coordonne l'exécution de plusieurs scrapers
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from .indeed_scraper import IndeedScraper
from .rekrute_scraper import RekruteScraper
from .emploi_ma_scraper import EmploiMaScraper
from .mjob_scraper import MJobScraper
from .base_scraper import BaseScraper


class ScraperManager:
    """Gestionnaire pour coordonner plusieurs scrapers"""
    
    def __init__(self):
        self.scrapers: Dict[str, BaseScraper] = {
            "indeed": IndeedScraper(),
            "rekrute": RekruteScraper(),
            "emploi_ma": EmploiMaScraper(),
            "m-job": MJobScraper(),
        }
    
    def get_scraper(self, source: str) -> Optional[BaseScraper]:
        """
        Obtenir un scraper par source
        
        Args:
            source: Nom de la source ("indeed", "rekrute", etc.)
        
        Returns:
            Instance du scraper ou None si non trouvé
        """
        return self.scrapers.get(source.lower())
    
    def list_sources(self) -> List[str]:
        """Retourne la liste des sources disponibles"""
        return list(self.scrapers.keys())
    
    def scrape_source(
        self,
        source: str,
        db: Session,
        query: str = "développeur",
        location: str = "Maroc",
        max_offers: int = 50
    ) -> Dict:
        """
        Scraper une source spécifique
        
        Args:
            source: Nom de la source
            db: Session SQLAlchemy
            query: Terme de recherche
            location: Localisation
            max_offers: Nombre maximum d'offres
        
        Returns:
            Dictionnaire avec les résultats
        """
        scraper = self.get_scraper(source)
        
        if not scraper:
            return {
                "success": False,
                "error": f"Source '{source}' non trouvée. Sources disponibles: {', '.join(self.list_sources())}",
                "offers_scraped": 0,
                "offers_saved": 0
            }
        
        try:
            print(f"   🔄 Démarrage du scraping de {source}...")
            import sys
            sys.stdout.flush()
            
            # Scraper les offres
            if source == "indeed":
                print(f"   📋 Scraping Indeed avec query='{query}', location='{location}'...")
                sys.stdout.flush()
                offers = scraper.scrape(query=query, location=location, max_offers=max_offers)
            elif source == "m-job":
                print(f"   📋 Scraping m-job avec location='{location}'...")
                sys.stdout.flush()
                offers = scraper.scrape(location=location, max_offers=max_offers)
            else:
                print(f"   📋 Scraping {source}...")
                sys.stdout.flush()
                offers = scraper.scrape()
            
            print(f"   ✅ {len(offers)} offres scrapées, sauvegarde en base de données...")
            sys.stdout.flush()
            
            # Sauvegarder en base de données
            saved_count = scraper.save_to_db(offers, db)
            
            print(f"   ✅ {saved_count} offres sauvegardées")
            sys.stdout.flush()
            
            return {
                "success": True,
                "source": source,
                "offers_scraped": len(offers),
                "offers_saved": saved_count,
                "query": query if source == "indeed" else None,
                "location": location if source == "indeed" else None,
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "source": source,
                "offers_scraped": 0,
                "offers_saved": 0
            }
    
    def scrape_all(
        self,
        db: Session,
        sources: Optional[List[str]] = None,
        query: str = "développeur",
        location: str = "Maroc",
        max_offers_per_source: int = 50
    ) -> Dict:
        """
        Scraper plusieurs sources
        
        Args:
            db: Session SQLAlchemy
            sources: Liste des sources à scraper (None = toutes)
            query: Terme de recherche (pour Indeed)
            location: Localisation (pour Indeed)
            max_offers_per_source: Nombre maximum d'offres par source
        
        Returns:
            Dictionnaire avec les résultats de toutes les sources
        """
        sources_to_scrape = sources or self.list_sources()
        results = {}
        total_scraped = 0
        total_saved = 0
        
        for source in sources_to_scrape:
            print(f"\n{'='*60}")
            print(f"🔄 Scraping de {source.upper()}")
            print(f"{'='*60}")
            
            result = self.scrape_source(
                source=source,
                db=db,
                query=query,
                location=location,
                max_offers=max_offers_per_source
            )
            
            results[source] = result
            
            if result["success"]:
                total_scraped += result["offers_scraped"]
                total_saved += result["offers_saved"]
        
        return {
            "success": True,
            "sources": results,
            "total_offers_scraped": total_scraped,
            "total_offers_saved": total_saved,
            "sources_count": len(sources_to_scrape)
        }

