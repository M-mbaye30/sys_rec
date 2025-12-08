from faker import Faker
import pandas as pd
import random
import numpy as np

# Initialiser Faker
fake = Faker()

# Nombre de profils étudiants à générer
num_records = 1000

# Listes de valeurs possibles pour chaque attribut
types_bac = ["L", "S", "ES", "ST", "Arabe"]
filieres = ["Gestion", "Droit", "Médecine", "Informatique", "Lettres", "Éducation", "Agro"]
universites_publiques = ["UCAD", "UGB", "UASZ", "UIDT", "UAD", "USSEIN", "UAM", "USO"]
universites_privees = ["ISM", "CESAG", "UNIS", "UCAO", "AFI-L'UE", "MIT Dakar", "Université du Sahel"]
regions = ["Dakar", "Thiès", "Saint-Louis", "Ziguinchor", "Bambey", "Tambacounda", "Rural"]
modes_apprentissage = ["Présentiel", "Distance"]

# Poids pour les distributions
weights_type_bac = [0.4, 0.5, 0.05, 0.03, 0.02]  # L, S, ES, ST, Arabe
weights_filieres = [0.25, 0.20, 0.15, 0.15, 0.10, 0.10, 0.05]  # Gestion, Droit, Médecine, Informatique, Lettres, Éducation, Agro
weights_universites_publiques = [0.5, 0.2, 0.1, 0.1, 0.05, 0.03, 0.01, 0.01]  # UCAD, UGB, UASZ, UIDT, UAD, USSEIN, UAM, USO
weights_universites_privees = [0.3, 0.25, 0.2, 0.1, 0.1, 0.03, 0.02]  # ISM, CESAG, UNIS, UCAO, AFI-L'UE, MIT Dakar, Université du Sahel
weights_regions = [0.5, 0.2, 0.1, 0.1, 0.05, 0.03, 0.02]  # Dakar, Thiès, Saint-Louis, Ziguinchor, Bambey, Tambacounda, Rural
weights_modes = [0.7, 0.3]  # Présentiel, Distance

# Générer des profils étudiants
data = []
for _ in range(num_records):
    # Générer des attributs de base
    type_bac = random.choices(types_bac, weights=weights_type_bac)[0]
    moyenne_bac = round(random.uniform(10, 20), 2)
    filiere = random.choices(filieres, weights=weights_filieres)[0]
    region = random.choices(regions, weights=weights_regions)[0]
    sexe = random.choice(["Homme", "Femme"])
    boursier = random.choice([True, False])
    age = random.randint(18, 22)
    mode_apprentissage = random.choices(modes_apprentissage, weights=weights_modes)[0]

    # Déterminer le type d'université (public/privé) en fonction du budget et de la filière
    if filiere == "Médecine" and moyenne_bac > 14:
        universite = random.choices(universites_publiques, weights=weights_universites_publiques)[0]
        type_universite = "Public"
        cout_annuel = 50000 if universite == "UCAD" else 25000  # Coût en FCFA pour les universités publiques
    elif filiere in ["Gestion", "Droit", "Informatique"] and random.random() < 0.7:
        universite = random.choices(universites_publiques, weights=weights_universites_publiques)[0]
        type_universite = "Public"
        cout_annuel = 25000
    else:
        universite = random.choices(universites_privees, weights=weights_universites_privees)[0]
        type_universite = "Privé"
        cout_annuel = random.randint(800000, 2000000)  # Coût en FCFA pour les universités privées

    # Ajouter le profil au dataset
    profile = {
        "Nom": fake.name(),
        "Type_Bac": type_bac,
        "Moyenne_Bac": moyenne_bac,
        "Filière_Souhaitée": filiere,
        "Région_Origine": region,
        "Sexe": sexe,
        "Boursier": boursier,
        "Âge": age,
        "Mode_Apprentissage": mode_apprentissage,
        "Type_Université": type_universite,
        "Université": universite,
        "Coût_Annuel_FCFA": cout_annuel,
    }
    data.append(profile)

# Créer un DataFrame
df = pd.DataFrame(data)

# Sauvegarder en CSV
df.to_csv("profils_etudiants_universites_senegal_2025.csv", index=False)
print(f"Données générées et sauvegardées dans profils_etudiants_universites_senegal_2025.csv ({num_records} enregistrements)")
