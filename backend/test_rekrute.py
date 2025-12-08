"""
Test du scraper Rekrute avec Selenium
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.database import get_db
from app.scrapers.rekrute_scraper import RekruteScraper

def test_rekrute():
    """Test du scraping Rekrute avec Selenium"""
    print("=" * 60)
    print("TEST DU SCRAPING REKRUTE (AVEC SELENIUM)")
    print("=" * 60)
    
    db = next(get_db())
    scraper = RekruteScraper()
    
    try:
        print(f"\n🔄 Scraping Rekrute.com (Casablanca)...")
        offers = scraper.scrape(location="Casablanca", max_offers=10)
        
        print(f"\n📊 Résultats:")
        print(f"   Offres trouvées: {len(offers)}")
        
        if offers:
            print(f"\n📋 Première offre:")
            for key, value in offers[0].items():
                if isinstance(value, list):
                    print(f"   {key}: {len(value)} éléments - {value[:3]}")
                else:
                    print(f"   {key}: {str(value)[:100]}")
            
            # Sauvegarder
            saved = scraper.save_to_db(offers, db)
            print(f"\n✅ {saved} offres sauvegardées")
        else:
            print(f"   ⚠️ Aucune offre trouvée")
    finally:
        scraper.close()
        db.close()

if __name__ == "__main__":
    test_rekrute()

