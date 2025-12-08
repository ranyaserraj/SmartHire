"""
Script pour lancer le scraping d'offres d'emploi
Usage: python run_scraping.py [source] [location] [max_offers]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.database import get_db
from app.scrapers.scraper_manager import ScraperManager

def main():
    """Lancer le scraping"""
    print("=" * 60)
    print("SCRAPING D'OFFRES D'EMPLOI")
    print("=" * 60)
    
    # Paramètres par défaut
    source = sys.argv[1] if len(sys.argv) > 1 else "rekrute"
    location = sys.argv[2] if len(sys.argv) > 2 else "Casablanca"
    max_offers = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    
    print(f"\n📋 Paramètres:")
    print(f"   Source: {source}")
    print(f"   Localisation: {location}")
    print(f"   Max offres: {max_offers}")
    
    # Obtenir une session de base de données
    db = next(get_db())
    
    try:
        # Créer le gestionnaire de scrapers
        manager = ScraperManager()
        
        # Lister les sources disponibles
        available_sources = manager.list_sources()
        print(f"\n📋 Sources disponibles: {', '.join(available_sources)}")
        
        if source not in available_sources:
            print(f"\n❌ Source '{source}' non trouvée!")
            print(f"   Sources disponibles: {', '.join(available_sources)}")
            return
        
        # Lancer le scraping
        print(f"\n🔄 Démarrage du scraping...")
        result = manager.scrape_source(
            source=source,
            db=db,
            query="développeur" if source == "indeed" else None,
            location=location,
            max_offers=max_offers
        )
        
        # Afficher les résultats
        print(f"\n📊 Résultats:")
        print(f"   Succès: {result['success']}")
        if result['success']:
            print(f"   Offres scrapées: {result['offers_scraped']}")
            print(f"   Offres sauvegardées: {result['offers_saved']}")
        else:
            print(f"   Erreur: {result.get('error', 'Erreur inconnue')}")
    
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
        print(f"\n✅ Scraping terminé")

if __name__ == "__main__":
    main()
