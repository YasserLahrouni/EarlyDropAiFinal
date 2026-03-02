from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class EtudiantBase(BaseModel):
    numero_etudiant: str
    nom: str
    prenom: str
    filiere: str
    promotion: int

class EtudiantCreate(EtudiantBase):
    user_id: Optional[int] = None
    email: Optional[str] = None

class EtudiantUpdate(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    filiere: Optional[str] = None
    promotion: Optional[int] = None

class EtudiantInDB(EtudiantBase):
    id: int
    user_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class Etudiant(EtudiantInDB):
    pass