"""
Script de test pour le système de matching CV/Offres
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.matching_service import MatchingService
from app.models.cv import CV
from app.models.offer import Offer
from app.database import SessionLocal


async def test_matching():
    """Test le système de matching"""
    print("=" * 60)
    print("🎯 TEST DU SYSTÈME DE MATCHING")
    print("=" * 60)
    
    db = SessionLocal()
    matching_service = MatchingService()
    
    try:
        # Récupérer un CV de test
        cv = db.query(CV).first()
        if not cv:
            print("❌ Aucun CV trouvé dans la base de données")
            return
        
        print(f"\n📄 CV Test:")
        print(f"   ID: {cv.id}")
        print(f"   Nom: {cv.nom_complet or 'N/A'}")
        print(f"   Ville: {cv.ville_actuelle or 'N/A'}")
        print(f"   Compétences: {len(cv.competences_extraites or [])} extraites")
        if cv.competences_extraites:
            print(f"   → {', '.join(cv.competences_extraites[:10])}")
        
        # Récupérer des offres de test
        offers = db.query(Offer).filter(Offer.est_active == True).limit(5).all()
        
        if not offers:
            print("\n❌ Aucune offre trouvée dans la base de données")
            return
        
        print(f"\n🔍 Test avec {len(offers)} offres\n")
        print("=" * 60)
        
        # Tester le matching
        results = []
        for i, offer in enumerate(offers, 1):
            print(f"\n📋 Offre {i}: {offer.titre}")
            print(f"   Entreprise: {offer.entreprise or 'N/A'}")
            print(f"   Ville: {offer.ville or 'N/A'}")
            print(f"   Compétences requises: {len(offer.competences_requises or [])} ")
            if offer.competences_requises:
                print(f"   → {', '.join(offer.competences_requises[:10])}")
            
            # Calculer le matching
            result = matching_service.calculate_match_score(cv, offer)
            results.append((offer, result))
            
            print(f"\n   ✨ RÉSULTATS:")
            print(f"   Score global: {result['score_global']:.1f}%")
            print(f"   Probabilité acceptation: {result['probabilite_acceptation']:.1f}%")
            print(f"\n   Détails:")
            for critere, detail in result['details'].items():
                print(f"   • {critere.capitalize()}: {detail['score']:.1f}% (poids: {detail['poids']:.0f}%)")
            
            if result['recommandations']:
                print(f"\n   💡 Recommandations:")
                for rec in result['recommandations']:
                    print(f"   → {rec}")
            
            print("=" * 60)
        
        # Résumé
        print(f"\n📊 RÉSUMÉ DU MATCHING")
        print("=" * 60)
        
        results.sort(key=lambda x: x[1]['score_global'], reverse=True)
        
        print(f"\n🏆 TOP 3 OFFRES:")
        for i, (offer, result) in enumerate(results[:3], 1):
            print(f"\n{i}. {offer.titre}")
            print(f"   Score: {result['score_global']:.1f}% | Acceptation: {result['probabilite_acceptation']:.1f}%")
            print(f"   {offer.entreprise or 'N/A'} • {offer.ville or 'N/A'}")
        
        # Statistiques
        scores = [r[1]['score_global'] for r in results]
        print(f"\n📈 STATISTIQUES:")
        print(f"   Score moyen: {sum(scores)/len(scores):.1f}%")
        print(f"   Meilleur score: {max(scores):.1f}%")
        print(f"   Score le plus faible: {min(scores):.1f}%")
        print(f"   Offres >= 80%: {sum(1 for s in scores if s >= 80)}")
        print(f"   Offres >= 60%: {sum(1 for s in scores if s >= 60)}")
        
        print("\n✅ Test terminé avec succès!")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


async def test_bulk_matching():
    """Test le matching en masse"""
    print("\n" + "=" * 60)
    print("🔍 TEST DU MATCHING EN MASSE")
    print("=" * 60)
    
    db = SessionLocal()
    matching_service = MatchingService()
    
    try:
        # Récupérer un CV
        cv = db.query(CV).first()
        if not cv:
            print("❌ Aucun CV trouvé")
            return
        
        # Récupérer toutes les offres actives
        offers = db.query(Offer).filter(Offer.est_active == True).limit(20).all()
        
        if not offers:
            print("❌ Aucune offre trouvée")
            return
        
        print(f"\n📄 CV: {cv.nom_complet or f'#{cv.id}'}")
        print(f"🔍 Analyse de {len(offers)} offres...")
        
        import time
        start = time.time()
        
        # Matching en masse
        results = matching_service.match_cv_with_offers(cv, offers, top_n=10)
        
        elapsed = time.time() - start
        
        print(f"\n✅ Matching terminé en {elapsed:.2f}s")
        print(f"📊 {len(results)} meilleures offres trouvées\n")
        
        for i, result in enumerate(results, 1):
            offer = result['offer']
            print(f"{i}. {offer.titre}")
            print(f"   Score: {result['score']:.1f}% | Acceptation: {result['probabilite']:.1f}%")
            print(f"   {offer.entreprise or 'N/A'} • {offer.ville or 'N/A'}")
            print()
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


async def main():
    """Fonction principale"""
    print("\n🚀 TESTS DU SYSTÈME DE MATCHING\n")
    
    # Test 1 : Matching simple
    await test_matching()
    
    # Test 2 : Matching en masse
    await test_bulk_matching()
    
    print("\n" + "=" * 60)
    print("✅ TOUS LES TESTS TERMINÉS")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())

