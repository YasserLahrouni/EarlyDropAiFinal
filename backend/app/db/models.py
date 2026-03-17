# backend/app/db/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # "admin", "enseignant", "etudiant"
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relations
    etudiant = relationship("Etudiant", back_populates="user", uselist=False)

class Etudiant(Base):
    __tablename__ = "etudiants"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    numero_etudiant = Column(String, unique=True, index=True, nullable=False)
    nom = Column(String, nullable=False)
    prenom = Column(String, nullable=False)
    filiere = Column(String, nullable=False)  # Ex: "Informatique", "IA"
    promotion = Column(String, nullable=False)  # Ex: "1AP", "3IIR"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relations
    user = relationship("User", back_populates="etudiant")
    donnees_academiques = relationship("DonneesAcademiques", back_populates="etudiant", cascade="all, delete-orphan", order_by="desc(DonneesAcademiques.id)")
    predictions = relationship("Prediction", back_populates="etudiant", cascade="all, delete-orphan", order_by="desc(Prediction.date_prediction)")

    @property
    def derniere_prediction(self):
        return self.predictions[0] if self.predictions else None

    @property
    def derniere_donnee_academique(self):
        return self.donnees_academiques[0] if self.donnees_academiques else None

class DonneesAcademiques(Base):
    __tablename__ = "donnees_academiques"
    
    id = Column(Integer, primary_key=True, index=True)
    etudiant_id = Column(Integer, ForeignKey("etudiants.id"), nullable=False)
    date_saisie = Column(DateTime(timezone=True), server_default=func.now())
    semestre = Column(Integer, nullable=False)  # 1 ou 2
    
    # Variables du cahier des charges (section 5)
    nombre_absences = Column(Integer, nullable=False)
    notes_controles = Column(Float, nullable=False)
    notes_examens = Column(Float, nullable=True)
    retards = Column(Integer, nullable=False, default=0)
    participation_cours = Column(Integer, nullable=False)  # 1-5
    temps_etude_estime = Column(Float, nullable=False)
    module = Column(String, nullable=True)
    
    # Relations
    etudiant = relationship("Etudiant", back_populates="donnees_academiques")

class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    etudiant_id = Column(Integer, ForeignKey("etudiants.id"), nullable=False)
    donnees_academiques_id = Column(Integer, ForeignKey("donnees_academiques.id"), nullable=True)
    date_prediction = Column(DateTime(timezone=True), server_default=func.now())
    
    # 👇 NOUVEAU CHAMP AJOUTÉ (conforme au cahier des charges)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    niveau_risque = Column(Integer, nullable=False)  # 0: Stable, 1: Warning, 2: Critical
    probabilite_stable = Column(Float, nullable=True)
    probabilite_warning = Column(Float, nullable=True)
    probabilite_critical = Column(Float, nullable=True)
    facteurs_importants = Column(JSON, nullable=True)
    version_modele = Column(String, nullable=True)
    
    # Relations
    etudiant = relationship("Etudiant", back_populates="predictions")
    donnees_academiques = relationship("DonneesAcademiques")

class Recommandation(Base):
    __tablename__ = "recommandations"
    
    id = Column(Integer, primary_key=True, index=True)
    etudiant_id = Column(Integer, ForeignKey("etudiants.id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=False)
    titre = Column(String, nullable=False)
    description = Column(String, nullable=False)
    type_recommandation = Column(String, nullable=False)  # "tutorat", "rattrapage", "entretien"
    est_appliquee = Column(Integer, default=0)
    date_application = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())