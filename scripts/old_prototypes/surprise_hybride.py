# 04_surprise_hybride.py  ← exécute ça MAINTENANT (remplace LightFM)
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from surprise import Dataset, Reader, SVD  # Surprise pour le collaboratif
from surprise.model_selection import train_test_split
from sentence_transformers import SentenceTransformer
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. Chargement ====================
print("Chargement des données...")
etudiants = pd.read_parquet("etudiants_AVEC_vecteurs_2025.parquet")
universites = pd.read_csv("universites_senegal_2025.csv")  # ton fichier

# Assure-toi que 'offre_vector' existe (du script précédent)
if 'offre_vector' in universites.columns:
    # Conversion de la string "[0.1, 0.2, ...]" en array numpy si nécessaire
    if isinstance(universites['offre_vector'].iloc[0], str):
        universites['offre_vector'] = universites['offre_vector'].apply(lambda x: np.fromstring(x.strip("[]").replace("\n", ""), sep=' '))

if 'offre_vector' not in universites.columns:
    model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
    universites['texte_offre'] = universites.apply(
        lambda x: f"{x['Nom']} {x['Type']} à {x['Localisation']} faculté {x['Faculté']} filière {x['Filière']} "
                  f"coût {int(x['Coût_Annuel_FCFA'])} FCFA critère {x['Critères_Admission']} "
                  f"logement {'disponible' if x['Capacité_Logement'] > 3000 else 'limité'}",
        axis=1
    )
    offre_vectors = model.encode(universites['texte_offre'].tolist(),
                                 batch_size=128,
                                 show_progress_bar=True,
                                 convert_to_numpy=True,
                                 normalize_embeddings=True)
    universites['offre_vector'] = list(offre_vectors)
    universites.to_csv("universites_senegal_2025.csv", index=False)  # Sauvegarde pour la suite
    print("Embeddings universités créés et sauvegardés.")

print(f"Chargés : {len(etudiants)} étudiants | {len(universites)} offres")

# ==================== 2. Création de données d'entraînement Surprise ====================
# On simule des ratings (1-5) réalistes pour chaque étudiant-offre
np.random.seed(42)
ratings = []
for idx, etu in etudiants.iterrows():
    # Ratings pour 5-10 offres qui matchent ses souhaits (plus haut si moyenne élevée)
    mask = (universites['Filière'].str.contains(etu['filiere_souhaitee_1'][:5], case=False, na=False) |
            universites['Filière'].str.contains(etu['filiere_souhaitee_2'][:5], case=False, na=False))
    candidats = universites[mask].index.tolist()
    if len(candidats) < 5:
        candidats += universites.sample(max(0, 5 - len(candidats))).index.tolist()
    
    num_ratings = min(len(candidats), np.random.randint(5, 11))
    selected = np.random.choice(candidats, size=num_ratings, replace=False)
    for item_idx in selected:
        # Rating basé sur similarité + moyenne bac (plus haute = meilleur rating)
        vec_etu = np.array(etu['profil_vector']).reshape(1, -1)
        sim = cosine_similarity(vec_etu, [universites.loc[item_idx, 'offre_vector']])[0][0]
        rating = max(1, min(5, round(3 + sim * 1.5 + (etu['Moyenne_Bac'] / 20) * 0.5)))
        ratings.append({
            'user_id': idx,  # index étudiant comme user_id
            'item_id': item_idx,  # index université comme item_id
            'rating': rating
        })

ratings_df = pd.DataFrame(ratings)
print(f"{len(ratings_df)} ratings simulés créés")

# Dataset Surprise
reader = Reader(rating_scale=(1, 5))
data = Dataset.load_from_df(ratings_df[['user_id', 'item_id', 'rating']], reader)
trainset, testset = train_test_split(data, test_size=0.2)

# ==================== 3. Entraînement Surprise (10 secondes max) ====================
print("Entraînement du modèle Surprise (SVD)...")
model_surprise = SVD(n_factors=50, n_epochs=20, lr_all=0.005, reg_all=0.02, random_state=42)
model_surprise.fit(trainset)

# Sauvegarde du modèle
import joblib
joblib.dump(model_surprise, "modele_surprise_2025.pkl")
print("Modèle Surprise sauvegardé")

# ==================== 4. Fonction de recommandation HYBRIDE finale ====================
def recommander_hybride(etudiant_idx, top_n=7):
    etu = etudiants.iloc[etudiant_idx]
    
    # 1. Score Surprise (collaboratif)
    scores_collab = []
    for item_idx in universites.index:
        pred = model_surprise.predict(etudiant_idx, item_idx).est
        scores_collab.append(pred)
    scores_collab = np.array(scores_collab)
    
    # 2. Score content-based (embeddings)
    vec_etu = np.array(etu['profil_vector']).reshape(1, -1)
    stacked = np.stack(universites['offre_vector'].values)
    scores_content = cosine_similarity(vec_etu, stacked)[0]
    
    # 3. Combinaison (60% collaboratif + 40% content)
    score_final = 0.6 * scores_collab + 0.4 * scores_content
    
    # 4. Filtres durs
    recs = universites.copy()
    recs['score_hybride'] = score_final
    recs = recs[recs['Coût_Annuel_FCFA'] <= etu['Coût_Annuel_FCFA'] * 1.5]
    if etu.get('besoin_logement', False):
        recs = recs[recs['Capacité_Logement'] > 1000]
    
    top = recs.sort_values('score_hybride', ascending=False).head(top_n)
    
    return top[['Nom', 'Faculté', 'Filière', 'Localisation', 'Coût_Annuel_FCFA', 'score_hybride']].round(4)

# ==================== 5. Tests live ====================
print("\nRECOMMANDATIONS HYBRIDES (Surprise + Content)")
for idx in [0, 100, 500, 999]:
    etu = etudiants.iloc[idx]
    print(f"\n{'='*90}")
    print(f"Étudiant #{idx} | {etu['Nom']} | Bac {etu['Type_Bac']} {etu['Moyenne_Bac']}/20")
    print(f"Souhaits : {etu['filiere_souhaitee_1']} / {etu['filiere_souhaitee_2']}")
    print(f"Budget : {etu['budget_max_annuel_fcfa']:,} FCFA → Top 7")
    print(recommander_hybride(idx, top_n=7))