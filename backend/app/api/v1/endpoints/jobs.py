from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.offer import Offer
from app.schemas.job import OfferCreate, OfferResponse, OfferSearchParams

router = APIRouter()

@router.post("/", response_model=OfferResponse)
def create_job(job_data: OfferCreate, db: Session = Depends(get_db)):
    new_job = Offer(**job_data.dict())
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@router.get("/search", response_model=List[OfferResponse])
def search_jobs(
    poste: Optional[str] = Query(None),
    ville: Optional[str] = Query(None),
    type_contrat: Optional[str] = Query(None),
    salaire_min: Optional[int] = Query(None),
    limit: int = Query(10),
    db: Session = Depends(get_db)
):
    query = db.query(Offer)
    
    if poste:
        query = query.filter(Offer.titre.ilike(f"%{poste}%"))
    if ville:
        query = query.filter(Offer.ville == ville)
    if type_contrat:
        query = query.filter(Offer.type_contrat == type_contrat)
    if salaire_min:
        query = query.filter(Offer.salaire_min >= salaire_min)
    
    jobs = query.limit(limit).all()
    return jobs

@router.get("/{job_id}", response_model=OfferResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Offer).filter(Offer.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Offer not found")
    return job

@router.get("/", response_model=List[OfferResponse])
def get_all_jobs(
    skip: int = Query(0),
    limit: int = Query(10),
    db: Session = Depends(get_db)
):
    jobs = db.query(Offer).offset(skip).limit(limit).all()
    return jobs


