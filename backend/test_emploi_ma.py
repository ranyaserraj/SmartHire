"""
Test du scraper Emploi.ma
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.database import get_db
from app.scrapers.emploi_ma_scraper import EmploiMaScraper

def test_emploi_ma():
    """Test du scraping Emploi.ma"""
    print("=" * 60)
    print("TEST DU SCRAPING EMPLOI.MA")
    print("=" * 60)
    
    db = next(get_db())
    scraper = EmploiMaScraper()
    
    print(f"\n🔄 Scraping Emploi.ma...")
    offers = scraper.scrape(query="développeur", max_offers=10)
    
    print(f"\n📊 Résultats:")
    print(f"   Offres trouvées: {len(offers)}")
    
    if offers:
        print(f"\n📋 Première offre:")
        for key, value in offers[0].items():
            if isinstance(value, list):
                print(f"   {key}: {len(value)} éléments")
            else:
                print(f"   {key}: {str(value)[:100]}")
        
        # Sauvegarder
        saved = scraper.save_to_db(offers, db)
        print(f"\n✅ {saved} offres sauvegardées")
    else:
        print(f"   ⚠️ Aucune offre trouvée")
    
    db.close()

if __name__ == "__main__":
    test_emploi_ma()

