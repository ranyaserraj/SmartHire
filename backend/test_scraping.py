"""
Script de test pour le scraping d'offres d'emploi
"""
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import get_db
from app.scrapers.scraper_manager import ScraperManager

def test_scraping():
    """Test du scraping Indeed"""
    print("=" * 60)
    print("TEST DU SCRAPING D'OFFRES D'EMPLOI")
    print("=" * 60)
    
    # Obtenir une session de base de données
    db = next(get_db())
    
    # Créer le gestionnaire de scrapers
    manager = ScraperManager()
    
    # Lister les sources disponibles
    print(f"\n📋 Sources disponibles: {', '.join(manager.list_sources())}")
    
    # Tester le scraping Indeed
    print(f"\n🔄 Test du scraping Indeed...")
    print(f"   Recherche: 'développeur'")
    print(f"   Localisation: 'Casablanca'")
    print(f"   Max offres: 10")
    
    result = manager.scrape_source(
        source="indeed",
        db=db,
        query="développeur",
        location="Casablanca",
        max_offers=10
    )
    
    print(f"\n📊 Résultats:")
    print(f"   Succès: {result['success']}")
    if result['success']:
        print(f"   Offres scrapées: {result['offers_scraped']}")
        print(f"   Offres sauvegardées: {result['offers_saved']}")
    else:
        print(f"   Erreur: {result.get('error', 'Erreur inconnue')}")
    
    db.close()
    print(f"\n✅ Test terminé")

if __name__ == "__main__":
    test_scraping()

