"""
Script de test pour le scraper m-job.ma
"""
import sys
from app.database import SessionLocal
from app.scrapers.mjob_scraper import MJobScraper

def test_mjob_scraper():
    """Tester le scraper m-job.ma"""
    print("="*60)
    print("TEST DU SCRAPING M-JOB.MA")
    print("="*60)
    
    db = SessionLocal()
    scraper = MJobScraper()
    
    try:
        print("\n🔄 Scraping m-job.ma (Casablanca)...")
        offers = scraper.scrape(location="Casablanca", max_offers=10)
        
        print(f"\n✅ {len(offers)} offres scrapées depuis m-job.ma")
        
        if offers:
            print(f"\n📊 Résultats:")
            print(f"   Offres trouvées: {len(offers)}")
            
            print(f"\n📋 Première offre:")
            first = offers[0]
            for key, value in first.items():
                if isinstance(value, list):
                    print(f"   {key}: {len(value)} éléments - {value[:5]}")
                else:
                    print(f"   {key}: {value}")
            
            # Sauvegarder en base de données
            print(f"\n💾 Sauvegarde en base de données...")
            saved_count = scraper.save_to_db(offers, db)
            print(f"✅ {saved_count} offres sauvegardées")
        else:
            print("⚠️ Aucune offre trouvée")
    
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        scraper.close()
        db.close()

if __name__ == "__main__":
    test_mjob_scraper()

