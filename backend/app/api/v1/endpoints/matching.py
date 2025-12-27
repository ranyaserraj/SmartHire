"""
Endpoints API pour le matching CV/Offres
"""
import logging
import time
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc

from app.core.deps import get_current_user
from app.database import get_db
from app.models.cv import CV
from app.models.offer import Offer
from app.models.matching_history import MatchingHistory
from app.schemas.matching import (
    MatchingRequest,
    MatchingResult,
    BulkMatchingRequest,
    BulkMatchingResponse,
    OfferWithMatch,
    MatchingDetails,
    MatchingDetail,
)
from app.services.matching_service import MatchingService

router = APIRouter()
logger = logging.getLogger(__name__)

# Service global
matching_service = MatchingService()


@router.post("/calculate", response_model=MatchingResult)
async def calculate_matching(
    payload: MatchingRequest,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Calcule le score de matching entre un CV et une offre
    """
    logger.info(f"🎯 Calcul matching: CV #{payload.cv_id} vs Offre #{payload.offer_id}")
    
    # Vérifier que le CV appartient à l'utilisateur
    cv = db.query(CV).filter(
        and_(CV.id == payload.cv_id, CV.user_id == current_user.id)
    ).first()
    
    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CV #{payload.cv_id} introuvable ou non autorisé"
        )
    
    # Récupérer l'offre
    offer = db.query(Offer).filter(Offer.id == payload.offer_id).first()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Offre #{payload.offer_id} introuvable"
        )
    
    try:
        # Calculer le matching
        result = matching_service.calculate_match_score(cv, offer)
        return MatchingResult(**result)
    
    except Exception as e:
        logger.exception("Erreur lors du calcul de matching")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul: {str(e)}"
        )


@router.post("/bulk", response_model=BulkMatchingResponse)
async def bulk_matching(
    payload: BulkMatchingRequest,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Match un CV avec toutes les offres disponibles et retourne les meilleures
    """
    logger.info(f"🔍 Matching en masse: CV #{payload.cv_id}")
    
    start_time = time.time()
    
    # Vérifier que le CV appartient à l'utilisateur
    cv = db.query(CV).filter(
        and_(CV.id == payload.cv_id, CV.user_id == current_user.id)
    ).first()
    
    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CV #{payload.cv_id} introuvable ou non autorisé"
        )
    
    # Récupérer les offres actives avec filtres
    query = db.query(Offer).filter(Offer.est_active == True)
    
    if payload.ville:
        query = query.filter(Offer.ville.ilike(f"%{payload.ville}%"))
    
    if payload.type_contrat:
        query = query.filter(Offer.type_contrat.ilike(f"%{payload.type_contrat}%"))
    
    # Limiter à 100 offres max pour performance
    offers = query.order_by(desc(Offer.date_publication)).limit(100).all()
    
    if not offers:
        return BulkMatchingResponse(
            cv_id=cv.id,
            total_offres_analysees=0,
            meilleures_offres=[],
            score_moyen=0.0,
            temps_calcul_secondes=0.0,
        )
    
    try:
        # Matcher le CV avec toutes les offres
        matches = matching_service.match_cv_with_offers(cv, offers, top_n=payload.top_n)
        
        # Convertir en schéma Pydantic
        meilleures_offres = []
        for match in matches:
            offer = match["offer"]
            meilleures_offres.append(
                OfferWithMatch(
                    id=offer.id,
                    titre=offer.titre,
                    entreprise=offer.entreprise,
                    ville=offer.ville,
                    type_contrat=offer.type_contrat,
                    salaire=offer.salaire,
                    date_publication=str(offer.date_publication) if offer.date_publication else None,
                    url_source=offer.url_source,
                    competences_requises=offer.competences_requises,
                    score_global=match["score"],
                    probabilite_acceptation=match["probabilite"],
                    details=MatchingDetails(**{
                        k: MatchingDetail(**v) for k, v in match["details"].items()
                    }),
                    recommandations=match["recommandations"],
                )
            )
        
        # Calculer le score moyen
        score_moyen = sum(m.score_global for m in meilleures_offres) / len(meilleures_offres) if meilleures_offres else 0.0
        
        temps_calcul = time.time() - start_time
        
        logger.info(f"✅ Matching terminé: {len(meilleures_offres)} offres en {temps_calcul:.2f}s")
        
        return BulkMatchingResponse(
            cv_id=cv.id,
            total_offres_analysees=len(offers),
            meilleures_offres=meilleures_offres,
            score_moyen=round(score_moyen, 1),
            temps_calcul_secondes=round(temps_calcul, 2),
        )
    
    except Exception as e:
        logger.exception("Erreur lors du matching en masse")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul: {str(e)}"
        )


@router.get("/recommended/{cv_id}", response_model=List[OfferWithMatch])
async def get_recommended_offers(
    cv_id: int,
    limit: int = Query(10, ge=1, le=50, description="Nombre d'offres à retourner"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère les offres recommandées pour un CV
    Équivalent à bulk_matching mais en GET
    """
    bulk_request = BulkMatchingRequest(cv_id=cv_id, top_n=limit)
    result = await bulk_matching(bulk_request, db, current_user)
    return result.meilleures_offres


@router.get("/stats/{cv_id}")
async def get_matching_stats(
    cv_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Récupère des statistiques sur le matching d'un CV
    """
    # Vérifier que le CV appartient à l'utilisateur
    cv = db.query(CV).filter(
        and_(CV.id == cv_id, CV.user_id == current_user.id)
    ).first()
    
    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CV #{cv_id} introuvable ou non autorisé"
        )
    
    # Récupérer quelques offres pour analyse
    offers = db.query(Offer).filter(Offer.est_active == True).limit(20).all()
    
    if not offers:
        return {
            "cv_id": cv_id,
            "total_offres_actives": 0,
            "score_moyen": 0.0,
            "meilleur_score": 0.0,
            "offres_excellentes": 0,  # >= 80%
            "offres_bonnes": 0,  # >= 60%
            "offres_moyennes": 0,  # >= 40%
        }
    
    # Calculer les matchings
    matches = matching_service.match_cv_with_offers(cv, offers, top_n=len(offers))
    
    scores = [m["score"] for m in matches]
    
    return {
        "cv_id": cv_id,
        "total_offres_actives": len(offers),
        "score_moyen": round(sum(scores) / len(scores), 1) if scores else 0.0,
        "meilleur_score": round(max(scores), 1) if scores else 0.0,
        "offres_excellentes": sum(1 for s in scores if s >= 80),
        "offres_bonnes": sum(1 for s in scores if 60 <= s < 80),
        "offres_moyennes": sum(1 for s in scores if 40 <= s < 60),
    }


@router.get("/match-cv-to-offer")
async def match_cv_to_offer(
    job_offer_id: int = Query(..., description="ID de l'offre d'emploi"),
    cv_id: Optional[int] = Query(None, description="ID d'un CV spécifique (optionnel)"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),
):
    """
    Match un ou tous les CVs de l'utilisateur avec une offre spécifique.
    Si cv_id est fourni, analyse uniquement ce CV.
    Sinon, analyse tous les CVs de l'utilisateur.
    Retourne la liste des CVs classés par score de compatibilité.
    """
    if cv_id:
        logger.info(f"🎯 Matching offre #{job_offer_id} avec le CV #{cv_id}")
    else:
        logger.info(f"🎯 Matching offre #{job_offer_id} avec tous les CVs de l'utilisateur #{current_user.id}")
    
    # Récupérer l'offre
    offer = db.query(Offer).filter(Offer.id == job_offer_id).first()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Offre #{job_offer_id} introuvable"
        )
    
    # Récupérer le(s) CV(s) à analyser
    if cv_id:
        # Un seul CV spécifique
        cv = db.query(CV).filter(
            and_(CV.id == cv_id, CV.user_id == current_user.id)
        ).first()
        
        if not cv:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"CV #{cv_id} introuvable ou non autorisé"
            )
        
        cvs = [cv]
    else:
        # Tous les CVs de l'utilisateur
        cvs = db.query(CV).filter(CV.user_id == current_user.id).all()
    
    if not cvs:
        return {
            "offer_id": job_offer_id,
            "total_cvs_analysed": 0,
            "matches": []
        }
    
    try:
        # Calculer le matching pour chaque CV
        matches = []
        best_match = None
        best_score = 0
        
        for cv in cvs:
            # Vérifier que le CV a des compétences
            if not cv.competences_extraites or len(cv.competences_extraites) == 0:
                logger.warning(f"CV #{cv.id} n'a pas de compétences extraites, ignoré")
                continue
            
            # Calculer le score
            result = matching_service.calculate_match_score(cv, offer)
            
            # Obtenir la comparaison des compétences
            skills_comparison = matching_service.get_skills_comparison(cv, offer)
            
            match_score = round(result["score_global"], 1)
            
            match_data = {
                "cv_id": cv.id,
                "cv_name": cv.nom_fichier,
                "match_score": match_score,
                "matched_skills": skills_comparison["matched_skills"],
                "missing_skills": skills_comparison["missing_skills"],
                "extra_skills": skills_comparison["extra_skills"],
                "result": result,
                "skills_comparison": skills_comparison,
            }
            
            matches.append(match_data)
            
            # Garder le meilleur match pour l'historique
            if match_score > best_score:
                best_score = match_score
                best_match = match_data
        
        # Trier par score décroissant
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        
        # Enregistrer UN SEUL historique pour le meilleur CV
        if best_match and matches:
            history_entry = MatchingHistory(
                user_id=current_user.id,
                cv_id=best_match["cv_id"],
                job_offer_id=offer.id,
                cv_name=best_match["cv_name"],
                job_title=offer.titre,
                company_name=offer.entreprise,
                score_global=best_match["match_score"],
                probabilite_acceptation=round(best_match["result"].get("probabilite_acceptation", 0), 1),
                score_competences=round(best_match["result"]["details"]["competences"]["score"], 1),
                score_experience=round(best_match["result"]["details"]["experience"]["score"], 1),
                score_localisation=round(best_match["result"]["details"]["localisation"]["score"], 1),
                score_formation=round(best_match["result"]["details"]["formation"]["score"], 1),
                score_langues=round(best_match["result"]["details"]["langues"]["score"], 1),
                competences_matchees=best_match["matched_skills"],
                competences_manquantes=best_match["missing_skills"],
                competences_bonus=best_match["extra_skills"],
                recommandations=best_match["result"].get("recommandations", []),
                matching_type="offer_to_cv",
            )
            
            db.add(history_entry)
            db.commit()
            logger.info(f"✅ Historique du meilleur matching enregistré (CV: {best_match['cv_name']}, Score: {best_score}%)")
        
        logger.info(f"✅ Matching terminé: {len(matches)} CVs analysés")
        
        # Retourner les résultats sans les données internes
        return {
            "offer_id": job_offer_id,
            "total_cvs_analysed": len(matches),
            "matches": [
                {
                    "cv_id": m["cv_id"],
                    "cv_name": m["cv_name"],
                    "match_score": m["match_score"],
                    "matched_skills": m["matched_skills"],
                    "missing_skills": m["missing_skills"],
                    "extra_skills": m["extra_skills"],
                }
                for m in matches
            ]
        }
    
    except Exception as e:
        logger.exception("Erreur lors du matching CV-to-Offer")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul: {str(e)}"
        )

