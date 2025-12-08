import pandas as pd
import numpy as np
import sys
import os
from pathlib import Path
from sqlalchemy import text, create_engine

# Ajouter le répertoire parent au path pour imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import engine, SessionLocal
from app.models import Base, University, Student

def create_database_if_not_exists():
    # Connexion à la base 'postgres' par défaut pour créer 'recsys'
    # Utilisation des variables d'environnement pour la connexion BDD
    db_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5433/postgres')
    try:
        # Isolation level AUTOCOMMIT est nécessaire pour CREATE DATABASE
        tmp_engine = create_engine(db_url, isolation_level='AUTOCOMMIT')
        with tmp_engine.connect() as conn:
            result = conn.execute(text("SELECT 1 FROM pg_database WHERE datname = 'recsys'"))
            if not result.fetchone():
                print("Création de la base de données 'recsys'...")
                conn.execute(text("CREATE DATABASE recsys"))
            else:
                print("La base de données 'recsys' existe déjà.")
    except Exception as e:
        print(f"Erreur lors de la création de la DB (vérifiez user/pass): {e}")

def init_database():
    create_database_if_not_exists()
    
    session = SessionLocal()
    try:
        # Activer l'extension vector
        print("Activation de l'extension pgvector...")
        try:
            session.execute(text('CREATE EXTENSION IF NOT EXISTS vector'))
            session.commit()
        except Exception as e:
            print(f"Erreur activation vector (peut-être déjà actif): {e}")
            session.rollback()

        # Créer les tables
        print("Création des tables...")
        Base.metadata.create_all(bind=engine)
        
        # Vérifier si la DB est vide
        if session.query(University).first() is not None:
            print("La base de données contient déjà des données. Suppression...")
            Base.metadata.drop_all(bind=engine)
            session.execute(text('CREATE EXTENSION IF NOT EXISTS vector'))
            session.commit()
            Base.metadata.create_all(bind=engine)

        print("Chargement des universités...")
        # Charger CSV Universités
        base_dir = Path(__file__).parent.parent
        csv_path = base_dir / "data/universites_senegal_2025.csv"
        if not csv_path.exists():
            print(f"Fichier non trouvé: {csv_path}")
            return

        df_univ = pd.read_csv(csv_path)
        
        universities_to_add = []
        for _, row in df_univ.iterrows():
            # Conversion vecteur string -> list
            vector_str = row['offre_vector']
            if isinstance(vector_str, str):
                # Nettoyage et conversion
                clean_str = vector_str.strip("[]").replace("\n", " ")
                vector_list = [float(x) for x in clean_str.split() if x]
            else:
                vector_list = []

            univ = University(
                nom=row['Nom'],
                faculte=row['Faculté'],
                filiere=row['Filière'],
                localisation=row['Localisation'],
                cout_annuel=int(row['Coût_Annuel_FCFA']),
                capacite_logement=int(row['Capacité_Logement']),
                criteres_admission=row['Critères_Admission'],
                type_etablissement=row['Type'],
                classement=int(row['Classement']) if pd.notna(row['Classement']) else None,
                offre_vector=vector_list
            )
            universities_to_add.append(univ)
        
        session.add_all(universities_to_add)
        session.commit()
        print(f"{len(universities_to_add)} universités ajoutées.")

        print("Chargement des étudiants...")
        # Charger Parquet Étudiants
        parquet_path = base_dir / "data/etudiants_AVEC_vecteurs_2025.parquet"
        if not parquet_path.exists():
            print(f"Fichier non trouvé: {parquet_path}")
        else:
            df_students = pd.read_parquet(parquet_path)
            
            students_to_add = []
            for _, row in df_students.iterrows():
                # Le vecteur est déjà un numpy array ou liste dans le parquet
                vector_data = row['profil_vector']
                if isinstance(vector_data, np.ndarray):
                    vector_list = vector_data.tolist()
                else:
                    vector_list = vector_data

                student = Student(
                    nom=row['Nom'],
                    type_bac=row['Type_Bac'],
                    moyenne_bac=float(row['Moyenne_Bac']),
                    budget=int(row['Coût_Annuel_FCFA']), # Mapping budget -> coût supporté
                    filiere_souhaitee_1=row.get('filiere_souhaitee_1', 'Non spécifié'),
                    filiere_souhaitee_2=row.get('filiere_souhaitee_2', 'Non spécifié'),
                    profil_vector=vector_list
                )
                students_to_add.append(student)
                
                # Commit par lots
                if len(students_to_add) >= 1000:
                    session.add_all(students_to_add)
                    session.commit()
                    students_to_add = []
            
            if students_to_add:
                session.add_all(students_to_add)
                session.commit()
            print(f"Total étudiants ajoutés.")

        print("✅ Migration terminée avec succès !")
        
    except Exception as e:
        print(f"Erreur lors de l'initialisation: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == '__main__':
    init_database()
