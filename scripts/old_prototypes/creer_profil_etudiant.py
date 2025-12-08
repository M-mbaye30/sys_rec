# 02_creer_profil_etudiant.py  ← exécute ça maintenant
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer

# 1. Charge ton fichier étudiants (change le nom si différent)
etudiants = pd.read_csv("profils_etudiants_univ_sene.csv")   # ← adapte le nom ici

print(f"Tu as {len(etudiants)} étudiants chargés")

# 2. On garde et on nettoie les colonnes importantes
cols_necessaires = ['etudiant_id', 'Sexe', 'Type_Bac', 'Moyenne_Bac', 'mention',
                    'filiere_souhaitee_1', 'filiere_souhaitee_2', 'budget_max_annuel_fcfa',
                    'preference_localisation', 'mode_apprentissage', 'besoin_logement']

# Si certaines colonnes n’existent pas, on les crée avec des valeurs par défaut
for col in cols_necessaires:
    if col not in etudiants.columns:
        print(f"Colonne manquante : {col} → je la crée avec des valeurs par défaut")
        if col == 'besoin_logement':
            etudiants[col] = np.random.choice([True, False], size=len(etudiants), p=[0.7, 0.3])
        elif col == 'filiere_souhaitee_1':
            etudiants[col] = 'Non spécifié'
        elif col == 'filiere_souhaitee_2':
            etudiants[col] = 'Non spécifié'
        elif col == 'budget_max_annuel_fcfa':
            etudiants[col] = 0
        elif col == 'preference_localisation':
            etudiants[col] = 'Non spécifié'
        elif col == 'mode_apprentissage':
            etudiants[col] = 'Non spécifié'
        else:
            etudiants[col] = 'Non spécifié' # Valeur par défaut générique pour les autres

# 3. Création du texte qui résume l’étudiant (c’est ça qu’on va transformer en vecteur)
etudiants['texte_complet'] = etudiants.apply(lambda x: f"""
{x['Sexe']} bac {x['Type_Bac']} moyenne {x['Moyenne_Bac']} veut étudier {x['filiere_souhaitee_1']}
budget maximum {x['budget_max_annuel_fcfa']} FCFA préfère {x['preference_localisation']} en {x['mode_apprentissage']}
{"logement nécessaire" if x['besoin_logement'] else "pas de logement"}
""".strip(), axis=1)

# 4. Chargement du modèle IA multilingue (la première fois ça télécharge ~420 Mo)
print("Téléchargement du modèle IA (version légère, 1 seule fois)...")
# Utilisation d'un modèle léger et rapide, compatible français
model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

# 5. Transformation de chaque texte en vecteur (ça prend 2-3 minutes pour 10 000 étudiants)
print("Création des profils vectoriels (patiente 2-3 minutes)...")
embeddings = model.encode(etudiants['texte_complet'].tolist(),
                          batch_size=64,
                          show_progress_bar=True,
                          convert_to_numpy=True)

# On ajoute le vecteur comme nouvelle colonne
etudiants['profil_vector'] = list(embeddings)

# 6. Quelques features numériques simples (très utiles plus tard)
etudiants['score_academique'] = etudiants['Moyenne_Bac'] / 20
etudiants['budget_normalise'] = etudiants['Coût_Annuel_FCFA'] / 3_000_000

# 7. Sauvegarde finale
etudiants.to_parquet("etudiants_AVEC_vecteurs_2025.parquet")   # format ultra rapide
etudiants.to_csv("etudiants_AVEC_vecteurs_2025.csv", index=False)

print("TERMINE !")
print("→ Tu as maintenant un super profil vectoriel pour chaque étudiant")
print("   Fichier créé : etudiants_AVEC_vecteurs_2025.parquet")