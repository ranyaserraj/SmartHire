"""
Script de test pour le service de scraping en arrière-plan
"""
import sys
import time
from app.database import SessionLocal
from app.services.background_scraper import background_scraper_service

def test_background_scraper():
    """Tester le service de scraping en arrière-plan"""
    print("="*60)
    print("TEST DU SERVICE DE SCRAPING EN ARRIÈRE-PLAN")
    print("="*60)
    
    # Vérifier le statut
    print("\n📊 Statut initial:")
    status = background_scraper_service.get_status()
    for key, value in status.items():
        print(f"   - {key}: {value}")
    
    # Démarrer le service
    print("\n🚀 Démarrage du service...")
    background_scraper_service.start()
    
    # Attendre un peu pour voir les logs
    print("\n⏳ Attente de 30 secondes pour observer le scraping...")
    print("   (Le scraping devrait démarrer dans 5 secondes)\n")
    
    for i in range(30):
        time.sleep(1)
        if i % 5 == 0:
            status = background_scraper_service.get_status()
            print(f"   [{i}s] Scraping en cours: {status['scraping_in_progress']}")
            sys.stdout.flush()
    
    # Vérifier le statut final
    print("\n📊 Statut final:")
    status = background_scraper_service.get_status()
    for key, value in status.items():
        print(f"   - {key}: {value}")
    
    # Vérifier dans la base de données
    print("\n🔍 Vérification dans la base de données...")
    db = SessionLocal()
    try:
        from app.models.job_offer import JobOffer
        count = db.query(JobOffer).count()
        print(f"   ✅ Nombre total d'offres dans la base: {count}")
        
        # Afficher les dernières offres
        recent_offers = db.query(JobOffer).order_by(JobOffer.date_scraping.desc()).limit(5).all()
        if recent_offers:
            print(f"\n   📋 Dernières {len(recent_offers)} offres:")
            for offer in recent_offers:
                print(f"      - {offer.titre} ({offer.source_site}) - {offer.date_scraping}")
        else:
            print("   ⚠️ Aucune offre trouvée dans la base de données")
    except Exception as e:
        print(f"   ❌ Erreur lors de la vérification: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
    
    print("\n" + "="*60)
    print("TEST TERMINÉ")
    print("="*60)

if __name__ == "__main__":
    test_background_scraper()

