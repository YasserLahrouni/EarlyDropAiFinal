from pydantic import BaseModel, Field
from typing import Optional

class DonneesAcademiquesBase(BaseModel):
    nombre_absences: int = Field(..., ge=0)
    notes_controles: float = Field(..., ge=0, le=20)
    notes_examens: Optional[float] = Field(None, ge=0, le=20)
    retards: int = Field(0, ge=0)
    participation_cours: int = Field(..., ge=1, le=5)
    temps_etude_estime: float = Field(..., ge=0)
    semestre: Optional[int] = Field(1, ge=1, le=2)
    module: Optional[str] = None