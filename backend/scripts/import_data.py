#!/usr/bin/env python
"""
Script d'import du dataset synthétique
Usage: python scripts/import_data.py data/dataset_emsi_1000.csv
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import random
from sqlalchemy.orm import Session
from app.db.base import SessionLocal
from app.db.models import Etudiant, DonneesAcademiques, User
from app.core.security import get_password_hash

def importer_dataset(csv_path: str):
    """Importe le dataset et crée les étudiants associés"""
    
    print(f"📥 Import du fichier: {csv_path}")
    
    # Lire le CSV
    df = pd.read_csv(csv_path)
    print(f"📊 {len(df)} lignes trouvées")
    
    db = SessionLocal()
    
    try:
        # Créer un admin si nécessaire
        admin = db.query(User).filter(User.email == "admin@emsi.ma").first()
        if not admin:
            admin = User(
                email="admin@emsi.ma",
                hashed_password=get_password_hash("admin123"),
                full_name="Administrateur EMSI",
                role="admin",
                is_active=1
            )
            db.add(admin)
            db.commit()
            print("✅ Admin créé")
        
        # Grouper par index pour simuler des étudiants
        # On va créer un étudiant pour chaque groupe de 3-4 lignes
        etudiants = {}
        
        for index, row in df.iterrows():
            # Simuler un etudiant_id basé sur l'index
            etudiant_id = index // 4 + 1  # 4 lignes par étudiant
            
            if etudiant_id not in etudiants:
                # Créer un nouvel étudiant
                email = f"etudiant{etudiant_id}@emsi.ma"
                
                # Vérifier si l'utilisateur existe déjà
                user = db.query(User).filter(User.email == email).first()
                if not user:
                    user = User(
                        email=email,
                        hashed_password=get_password_hash("etudiant123"),
                        full_name=f"Étudiant {etudiant_id}",
                        role="etudiant",
                        is_active=1
                    )
                    db.add(user)
                    db.flush()
                
                # Créer l'étudiant
                filieres = ["GI", "GC", "GPR", "GE"]
                prenoms = ["Jean", "Marie", "Pierre", "Sophie", "Luc", "Emma", "Paul", "Julie"]
                noms = ["Dupont", "Martin", "Bernard", "Petit", "Robert", "Richard", "Durand", "Moreau"]
                
                etudiant = Etudiant(
                    user_id=user.id,
                    numero_etudiant=f"E{etudiant_id:04d}",
                    nom=random.choice(noms),
                    prenom=random.choice(prenoms),
                    filiere=random.choice(filieres),
                    promotion=random.randint(1, 3)
                )
                db.add(etudiant)
                db.flush()
                etudiants[etudiant_id] = etudiant.id
                print(f"✅ Étudiant {etudiant_id} créé: {etudiant.prenom} {etudiant.nom} - {etudiant.filiere}")
            
            # Ajouter les données académiques
            modules = ["Mathématiques", "Programmation", "Base de données", "Réseaux", "Algorithmique", "Statistiques"]
            
            donnees = DonneesAcademiques(
                etudiant_id=etudiants[etudiant_id],
                semestre=random.choice([1, 2]),
                nombre_absences=int(row['nombre_absences']),
                notes_controles=float(row['notes_controles']),
                notes_examens=float(row['notes_examens']) if pd.notna(row['notes_examens']) else None,
                retards=int(row['retards']),
                participation_cours=int(row['participation_cours']),
                temps_etude_estime=float(row['temps_etude_estime']),
                module=random.choice(modules)
            )
            db.add(donnees)
        
        db.commit()
        print(f"🎉 Import terminé! {len(etudiants)} étudiants créés avec {len(df)} lignes de données")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/import_data.py <chemin_csv>")
        sys.exit(1)
    
    importer_dataset(sys.argv[1])