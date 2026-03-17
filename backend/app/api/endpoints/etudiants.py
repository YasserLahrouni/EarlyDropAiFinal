from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ...db.base import get_db
from ...db.models import Etudiant as DBEtudiant
from ...db.models import User as DBUser
from ...schemas.etudiant import EtudiantCreate, Etudiant as PydanticEtudiant, EtudiantUpdate
from ..deps import get_current_admin, get_current_enseignant, get_current_active_user
from ...core.security import get_password_hash

router = APIRouter(prefix="/etudiants", tags=["Étudiants"])

@router.get("/", response_model=List[PydanticEtudiant])
async def lire_tous_etudiants(
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_active_user)
):
    etudiants = db.query(DBEtudiant).offset(skip).limit(limit).all()
    return etudiants

@router.get("/{etudiant_id}", response_model=PydanticEtudiant)
async def lire_etudiant(
    etudiant_id: int,
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_active_user)
):
    etudiant = db.query(DBEtudiant).filter(DBEtudiant.id == etudiant_id).first()
    if not etudiant:
        raise HTTPException(404, "Étudiant non trouvé")
    return etudiant

@router.post("/", response_model=PydanticEtudiant, status_code=status.HTTP_201_CREATED)
async def creer_etudiant(
    etudiant_data: EtudiantCreate,
    db: Session = Depends(get_db),
    admin: DBUser = Depends(get_current_admin)
):
    # Vérifier si le numéro étudiant existe déjà
    existing = db.query(DBEtudiant).filter(
        DBEtudiant.numero_etudiant == etudiant_data.numero_etudiant
    ).first()
    if existing:
        raise HTTPException(400, "Numéro étudiant déjà utilisé")
    
    # Gérer la création de l'utilisateur associé si email fourni
    user_id = etudiant_data.user_id
    if etudiant_data.email and not user_id:
        hashed = get_password_hash("password123")
        db_user = DBUser(
            email=etudiant_data.email,
            hashed_password=hashed,
            full_name=f"{etudiant_data.nom} {etudiant_data.prenom}",
            role="etudiant",
            is_active=1
        )
        db.add(db_user)
        db.flush()
        user_id = db_user.id
    
    # Créer l'étudiant
    db_etudiant = DBEtudiant(
        user_id=user_id,
        numero_etudiant=etudiant_data.numero_etudiant,
        nom=etudiant_data.nom,
        prenom=etudiant_data.prenom,
        filiere=etudiant_data.filiere,
        promotion=etudiant_data.promotion
    )
    db.add(db_etudiant)
    db.commit()
    db.refresh(db_etudiant)
    return db_etudiant

@router.put("/{etudiant_id}", response_model=PydanticEtudiant)
async def modifier_etudiant(
    etudiant_id: int,
    etudiant_data: EtudiantUpdate,
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_enseignant)
):
    etudiant = db.query(DBEtudiant).filter(DBEtudiant.id == etudiant_id).first()
    if not etudiant:
        raise HTTPException(404, "Étudiant non trouvé")
    
    for key, value in etudiant_data.dict(exclude_unset=True).items():
        setattr(etudiant, key, value)
    
    db.commit()
    db.refresh(etudiant)
    return etudiant

@router.delete("/{etudiant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def supprimer_etudiant(
    etudiant_id: int,
    db: Session = Depends(get_db),
    admin: DBUser = Depends(get_current_admin)
):
    etudiant = db.query(DBEtudiant).filter(DBEtudiant.id == etudiant_id).first()
    if not etudiant:
        raise HTTPException(404, "Étudiant non trouvé")
    
    db.delete(etudiant)
    db.commit()
    return None