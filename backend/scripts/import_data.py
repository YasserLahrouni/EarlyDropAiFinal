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
from app.db.models import Etudiant, DonneesAcademiques, User, Prediction
from app.core.security import get_password_hash
from app.services.prediction_service import prediction_service

def importer_dataset(csv_path: str):
    """Importe le dataset et crée les étudiants associés avec prédictions"""
    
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
        etudiants = {}
        
        for index, row in df.iterrows():
            etudiant_id = index // 4 + 1  # 4 lignes par étudiant
            
            if etudiant_id not in etudiants:
                email = f"etudiant{etudiant_id}@emsi.ma"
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
                # Créer l'étudiant
                # Nouveaux noms marocains (Expansion)
                prenoms_m = ["Youssef", "Amine", "Hamza", "Mohamed", "Omar", "Mehdi", "Anas", "Saad", "Reda", "Ahmed", "Khalid", "Yassine", "Abderrahmane", "Badr", "Driss", "Faycal", "Hassan", "Ismail", "Jaouad", "Karim"]
                prenoms_f = ["Fatima", "Salma", "Leila", "Kenza", "Sara", "Meriem", "Ghita", "Houda", "Zineb", "Imane", "Asmae", "Sofia", "Chaimae", "Dounia", "Hajar", "Ikram", "Jihane", "Lamyae", "Nawal", "Oumaima"]
                noms = ["El Idrissi", "Benani", "Tazi", "Mansouri", "El Amrani", "Alami", "Berrada", "Chraibi", "Filali", "Bennani", "Ouazzani", "Hassani", "Aboulouafa", "Belkhayat", "Bouzidi", "Cherkaoui", "Daoudi", "El Fassi", "Guerrouj", "Hajji", "Jabri", "Kabbaj", "Lahlou", "Mernissi", "Naji", "Oualid", "Rami", "Sbihi", "Tahiri", "Zouhair"]

                genre = random.choice(["m", "f"])
                prenom = random.choice(prenoms_m if genre == "m" else prenoms_f)
                nom = random.choice(noms)

                # --- LOGIQUE EMSI ---
                year = random.randint(1, 5)
                filiere = "Informatique" # Par défaut pour 1, 2, 3
                promotion = f"{year}ème année"

                if year == 1:
                    promotion = "1AP"
                elif year == 2:
                    promotion = "2AP"
                elif year == 3:
                    promotion = "3IIR"
                elif year >= 4:
                    filiere = random.choice(["Informatique AI", "Informatique Cybersecurity"])
                    promotion = "4ème année" if year == 4 else "5ème année"

                etudiant = Etudiant(
                    user_id=user.id,
                    numero_etudiant=f"E{etudiant_id:04d}",
                    nom=nom,
                    prenom=prenom,
                    filiere=filiere,
                    promotion=promotion
                )

                
                db.add(etudiant)
                db.flush()
                etudiants[etudiant_id] = etudiant.id
                print(f"✅ Étudiant {etudiant_id} créé")
            
            modules = ["Mathématiques", "Programmation", "Base de données", "Réseaux", "Algorithmique", "Statistiques"]
            
            
            # --- LOGIQUE D'AFFICHAGE (Notes sur 20) ---
            # On génère des notes réalistes pour l'affichage (Database)
            # Mais on utilisera les données brutes du CSV pour la prédiction (IA)
            note_display_controles = random.uniform(8.5, 18.0)
            note_display_examens = random.uniform(9.0, 19.0)
            
            # Si l'étudiant a beaucoup d'absences, on baisse un peu la note d'affichage pour la cohérence
            if int(row['nombre_absences']) > 10:
                note_display_controles -= 2
                note_display_examens -= 2

            donnees = DonneesAcademiques(
                etudiant_id=etudiants[etudiant_id],
                semestre=random.choice([1, 2]),
                nombre_absences=int(row['nombre_absences']),
                notes_controles=round(note_display_controles, 2), # Affichage sur 20
                notes_examens=round(note_display_examens, 2),     # Affichage sur 20
                retards=int(row['retards']),
                participation_cours=int(row['participation_cours']),
                temps_etude_estime=float(row['temps_etude_estime']),
                module=random.choice(modules)
            )
            db.add(donnees)
            db.flush()

            # --- AJOUT DE LA PRÉDICTION (Basée sur les données brutes du CSV) ---
            try:
                # L'IA utilise les données EXACTES du fichier CSV pour calculer le risque réel
                pred_features = {
                    "nombre_absences": int(row['nombre_absences']),
                    "notes_controles": float(row['notes_controles']), # Valeur brute (ex: 0.7, 1.8)
                    "notes_examens": float(row['notes_examens']) if pd.notna(row['notes_examens']) else 10.0,
                    "retards": int(row['retards']),
                    "participation_cours": int(row['participation_cours']),
                    "temps_etude_estime": float(row['temps_etude_estime'])
                }
                
                resultat = prediction_service.predict(pred_features)
                
                prediction = Prediction(
                    etudiant_id=etudiants[etudiant_id],
                    donnees_academiques_id=donnees.id,
                    niveau_risque=resultat["niveau_risque"],
                    probabilite_stable=resultat["probabilites"]["stable"],
                    probabilite_warning=resultat["probabilites"]["warning"],
                    probabilite_critical=resultat["probabilites"]["critical"],
                    facteurs_importants=resultat["facteurs_importants"],
                    version_modele="v1"
                )
                db.add(prediction)
            except Exception as e:
                print(f"⚠️ Erreur prédiction pour étudiant {etudiant_id}: {e}")

        db.commit()
        print(f"🎉 Import terminé! {len(etudiants)} étudiants avec prédictions.")
        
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