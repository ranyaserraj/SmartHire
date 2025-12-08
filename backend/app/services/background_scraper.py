"""
Service de scraping en arrière-plan
Exécute le scraping automatiquement sans bloquer l'application
"""
import threading
import time
import sys
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.scrapers.scraper_manager import ScraperManager
from app.core.config import settings


class BackgroundScraperService:
    """Service pour exécuter le scraping en arrière-plan"""
    
    def __init__(self):
        self.scraper_manager = ScraperManager()
        self.thread: Optional[threading.Thread] = None
        self.is_running = False
        self.is_enabled = getattr(settings, 'AUTO_SCRAPING_ENABLED', True)
        self.interval_hours = getattr(settings, 'SCRAPING_INTERVAL_HOURS', 6)  # Par défaut toutes les 6 heures
        self.last_scraping_time: Optional[datetime] = None
        self.scraping_in_progress = False
    
    def start(self):
        """Démarrer le service de scraping en arrière-plan"""
        print("🔍 Vérification du service de scraping...")
        print(f"   - AUTO_SCRAPING_ENABLED: {self.is_enabled}")
        print(f"   - SCRAPING_INTERVAL_HOURS: {self.interval_hours}")
        sys.stdout.flush()
        
        if not self.is_enabled:
            print("🔕 Scraping automatique désactivé")
            sys.stdout.flush()
            return
        
        if self.is_running:
            print("⚠️ Le service de scraping est déjà en cours d'exécution")
            sys.stdout.flush()
            return
        
        self.is_running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        print("🚀 Service de scraping en arrière-plan démarré")
        sys.stdout.flush()
        
        # Lancer le premier scraping après un court délai (pour laisser l'application se stabiliser)
        def delayed_start():
            try:
                time.sleep(5)  # Attendre 5 secondes pour que l'application soit complètement démarrée
                print("🔄 Lancement du premier scraping en arrière-plan...")
                sys.stdout.flush()
                self._run_scraping_once()
            except Exception as e:
                print(f"❌ Erreur dans delayed_start: {e}")
                import traceback
                traceback.print_exc()
                sys.stdout.flush()
        
        # Lancer le thread (daemon=True pour ne pas bloquer l'arrêt de l'application)
        # Mais on s'assure que le scraping se termine correctement
        first_scraping_thread = threading.Thread(target=delayed_start, daemon=True)
        first_scraping_thread.start()
    
    def stop(self):
        """Arrêter le service de scraping"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("🛑 Service de scraping arrêté")
        sys.stdout.flush()
    
    def _run_loop(self):
        """Boucle principale du service"""
        while self.is_running:
            try:
                # Attendre l'intervalle configuré
                time.sleep(self.interval_hours * 3600)  # Convertir heures en secondes
                
                if not self.is_running:
                    break
                
                # Lancer le scraping
                self._run_scraping_once()
                
            except Exception as e:
                print(f"❌ Erreur dans la boucle de scraping: {e}")
                import traceback
                traceback.print_exc()
                sys.stdout.flush()
                # En cas d'erreur, attendre 1 heure avant de réessayer
                time.sleep(3600)
    
    def _run_scraping_once(self):
        """Exécuter un cycle de scraping"""
        if self.scraping_in_progress:
            print("⏳ Scraping déjà en cours, on attend...")
            sys.stdout.flush()
            return
        
        self.scraping_in_progress = True
        db: Session = None
        
        try:
            print("\n" + "="*60)
            print("🔄 Démarrage du scraping automatique en arrière-plan...")
            print("="*60)
            sys.stdout.flush()
            
            db = SessionLocal()
            print("✅ Connexion à la base de données établie")
            sys.stdout.flush()
            
            # Scraper uniquement Rekrute pour l'instant (le plus fiable)
            sources_to_scrape = ["rekrute"]
            print(f"📋 Sources à scraper: {', '.join(sources_to_scrape)}")
            sys.stdout.flush()
            
            # Augmenter le nombre d'offres pour avoir plus de chances de trouver de nouvelles offres
            max_offers = getattr(settings, 'SCRAPING_MAX_OFFERS', 100)  # Par défaut 100 au lieu de 50
            print(f"📊 Nombre maximum d'offres par source: {max_offers}")
            sys.stdout.flush()
            
            results = self.scraper_manager.scrape_all(
                db=db,
                sources=sources_to_scrape,
                max_offers_per_source=max_offers
            )
            
            self.last_scraping_time = datetime.now()
            
            print("\n📊 Résultats du scraping:")
            print(f"   - Success: {results.get('success', False)}")
            print(f"   - Offres scrapées: {results.get('total_offers_scraped', 0)}")
            print(f"   - Offres sauvegardées: {results.get('total_offers_saved', 0)}")
            sys.stdout.flush()
            
            if results.get("success"):
                total_scraped = results.get("total_offers_scraped", 0)
                total_saved = results.get("total_offers_saved", 0)
                print(f"\n✅ Scraping terminé: {total_scraped} offres scrapées, {total_saved} sauvegardées")
                print("="*60 + "\n")
                sys.stdout.flush()
            else:
                print(f"\n⚠️ Scraping terminé avec des erreurs:")
                print(f"   {results}")
                print("="*60 + "\n")
                sys.stdout.flush()
                
        except Exception as e:
            print(f"\n❌ Erreur lors du scraping automatique: {e}")
            import traceback
            traceback.print_exc()
            print("="*60 + "\n")
            sys.stdout.flush()
        
        finally:
            if db:
                db.close()
                print("🔒 Connexion à la base de données fermée")
                sys.stdout.flush()
            self.scraping_in_progress = False
    
    def get_status(self) -> dict:
        """Obtenir le statut du service"""
        return {
            "enabled": self.is_enabled,
            "running": self.is_running,
            "scraping_in_progress": self.scraping_in_progress,
            "last_scraping_time": self.last_scraping_time.isoformat() if self.last_scraping_time else None,
            "interval_hours": self.interval_hours,
            "next_scraping_time": (
                (self.last_scraping_time + timedelta(hours=self.interval_hours)).isoformat()
                if self.last_scraping_time else None
            )
        }
    
    def trigger_manual_scraping(self):
        """Déclencher un scraping manuel (en arrière-plan)"""
        if self.scraping_in_progress:
            return {"success": False, "message": "Un scraping est déjà en cours"}
        
        threading.Thread(target=self._run_scraping_once, daemon=True).start()
        return {"success": True, "message": "Scraping manuel déclenché en arrière-plan"}


# Instance globale du service
background_scraper_service = BackgroundScraperService()

