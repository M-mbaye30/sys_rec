import pandas as pd
import random

# Données structurées : Universités avec Facultés et Filières réalistes (basé sur sources 2024-2025)
universites_publiques = [
    {
        "Nom": "UCAD", "Localisation": "Dakar", "Classement": 1, "Capacité_Logement": 20000,
        "Facultes_Filieres": {
            "FASEG": ["Économie-Gestion", "Comptabilité-Gestion", "Finance Internationale"],
            "FSJP": ["Droit des Affaires", "Droit Public", "Science Politique"],
            "FLSH": ["Lettres Françaises", "Histoire", "Sociologie"],
            "FST": ["Mathématiques", "Informatique", "Physique"],
            "FMPO": ["Médecine Générale", "Pharmacie", "Chirurgie Dentaire"],
            "FASTEF": ["Sciences de l'Éducation", "Enseignement Primaire", "Pédagogie Inclusive"]
        }
    },
    {
        "Nom": "UGB", "Localisation": "Saint-Louis", "Classement": 2, "Capacité_Logement": 5000,
        "Facultes_Filieres": {
            "UFR SHS": ["Lettres Modernes", "Histoire", "Sociologie"],
            "UFR SEG": ["Économie-Gestion", "Administration Économique"],
            "UFR JPS": ["Droit Privé", "Science Politique"],
            "UFR SAT": ["Mathématiques-Informatique", "Physique-Chimie"],
            "UFR Sante": ["Santé Publique", "Chirurgie Générale"]
        }
    },
    {
        "Nom": "UASZ", "Localisation": "Ziguinchor", "Classement": 3, "Capacité_Logement": 3000,
        "Facultes_Filieres": {
            "UFR SES": ["Économie", "Gestion", "Sociologie"],
            "UFR ST": ["Mathématiques", "Informatique", "Géosciences"],
            "UFR LASH": ["Lettres", "Histoire", "Géographie"],
            "UFR Sante": ["Santé Publique", "Nutrition"]
        }
    },
    {
        "Nom": "UIDT", "Localisation": "Thiès", "Classement": 4, "Capacité_Logement": 4000,
        "Facultes_Filieres": {
            "UFR SI": ["Génie Civil", "Informatique", "Mécanique des Sols"],
            "UFR Sante": ["Médecine Interne", "Pédiatrie", "Gynécologie"],
            "UFR SEG": ["Économie-Gestion", "Sciences de Données"]
        }
    },
    {
        "Nom": "UAD", "Localisation": "Bambey", "Classement": 5, "Capacité_Logement": 2000,
        "Facultes_Filieres": {
            "UFR ECOMIJ": ["Économie-Management", "Ingénierie Juridique"],
            "UFR SDD": ["Santé Publique", "Développement Durable"],
            "UFR SATIC": ["Informatique", "Statistique", "Technologies de l'Info"]
        }
    },
    {
        "Nom": "USSEIN", "Localisation": "Sine-Saloum", "Classement": 6, "Capacité_Logement": 1000,
        "Facultes_Filieres": {
            "UFR Agronomie": ["Agronomie", "Élevage", "Pêche-Aquaculture", "Nutrition"],
            "UFR SES": ["Économie Rurale", "Gestion Agricole"]
        }
    },
    {
        "Nom": "UAM", "Localisation": "Diamniadio", "Classement": 7, "Capacité_Logement": 1500,
        "Facultes_Filieres": {
            "Polytech Diamniadio": ["Génie Civil", "Informatique", "Énergie Renouvelable", "Gestion", "Santé Publique"]
        }
    },
    {
        "Nom": "USO", "Localisation": "Tambacounda", "Classement": 8, "Capacité_Logement": 1000,
        "Facultes_Filieres": {
            "UFR Lettres": ["Lettres", "Histoire", "Gestion Locale"],
            "UFR SES": ["Économie", "Développement Rural"]
        }
    }
]

universites_privees = [
    {
        "Nom": "ISM", "Localisation": "Dakar", "Classement": 1, "Capacité_Logement": 2000,
        "Facultes_Filieres": {
            "École Management": ["Gestion", "Finance", "Marketing"],
            "École Ingénieurs": ["Informatique", "Génie Logiciel"],
            "École Droit": ["Droit des Affaires", "Droit International"],
            "Madiba Leadership": ["Science Politique", "Gouvernance"]
        }
    },
    {
        "Nom": "CESAG", "Localisation": "Dakar", "Classement": 2, "Capacité_Logement": 1500,
        "Facultes_Filieres": {
            "Business School": ["Gestion PME-PMI", "Finance", "Marketing Digital", "Évaluation Projets"]
        }
    },
    {
        "Nom": "UNIS", "Localisation": "Dakar", "Classement": 3, "Capacité_Logement": 1000,
        "Facultes_Filieres": {
            "Faculté SEG": ["Économie-Gestion", "Comptabilité"],
            "Faculté Santé": ["Santé Publique", "Nutrition"],
            "Faculté ST": ["Informatique", "Mathématiques"]
        }
    },
    {
        "Nom": "UCAO", "Localisation": "Dakar", "Classement": 4, "Capacité_Logement": 800,
        "Facultes_Filieres": {
            "ISG Saint Michel": ["Gestion", "Comptabilité-Finance", "Droit", "Informatique", "Logistique"]
        }
    },
    {
        "Nom": "AFI-L'UE", "Localisation": "Dakar", "Classement": 5, "Capacité_Logement": 500,
        "Facultes_Filieres": {
            "Management": ["Gestion", "Finance", "Marketing"],
            "Juridique Fiscal": ["Droit Fiscal", "Management Juridique"],
            "Informatique": ["Réseaux", "Développement Web"]
        }
    },
    {
        "Nom": "MIT Dakar", "Localisation": "Dakar", "Classement": 6, "Capacité_Logement": 300,
        "Facultes_Filieres": {
            "Ingénierie": ["Informatique", "Télécommunications", "Data Science", "IA", "Cybersécurité"],
            "Management": ["Finance", "Marketing"]
        }
    },
    {
        "Nom": "Université du Sahel", "Localisation": "Dakar", "Classement": 7, "Capacité_Logement": 200,
        "Facultes_Filieres": {
            "Faculté SEG": ["Économie-Gestion"],
            "Faculté Santé": ["Santé Publique"]
        }
    }
]

# Fonction pour générer Critères Admission (simplifié)
def generer_criteres(filiere):
    if "Médecine" in filiere or "Santé" in filiere:
        return ">14/20 + Concours"
    elif "Gestion" in filiere or "Économie" in filiere:
        return ">=12/20"
    else:
        return ">=10/20"

# Générer données publiques
data_publiques = []
for uni in universites_publiques:
    for faculte, filieres in uni["Facultes_Filieres"].items():
        for filiere in filieres:
            cout_annuel = 25000 if "Médecine" not in filiere else 50000
            data_publiques.append({
                "Nom": uni["Nom"],
                "Type": "Public",
                "Localisation": uni["Localisation"],
                "Classement": uni["Classement"],
                "Faculté": faculte,
                "Filière": filiere,
                "Coût_Annuel_FCFA": cout_annuel,
                "Capacité_Logement": uni["Capacité_Logement"],
                "Places_Disponibles": random.randint(100, 600),  # Plus en public
                "Critères_Admission": generer_criteres(filiere)
            })

# Générer données privées
data_privees = []
for uni in universites_privees:
    for faculte, filieres in uni["Facultes_Filieres"].items():
        for filiere in filieres:
            cout_annuel = random.randint(800000, 2000000)
            data_privees.append({
                "Nom": uni["Nom"],
                "Type": "Privé",
                "Localisation": uni["Localisation"],
                "Classement": uni["Classement"],
                "Faculté": faculte,
                "Filière": filiere,
                "Coût_Annuel_FCFA": cout_annuel,
                "Capacité_Logement": uni["Capacité_Logement"],
                "Places_Disponibles": random.randint(20, 250),  # Moins en privé
                "Critères_Admission": generer_criteres(filiere)
            })

# Combiner et exporter
data_universites = data_publiques + data_privees
df_universites = pd.DataFrame(data_universites)
df_universites.to_csv("universites_senegal_realistes_2025.csv", index=False)
print(f"Données réalistes générées et sauvegardées dans universites_senegal_realistes_2025.csv ({len(data_universites)} enregistrements)")
print("\nAperçu du DF :")
print(df_universites.head(10))