"""
Service pour gérer les modèles d'embeddings NLP.
Charge et utilise SentenceTransformer pour la vectorisation.
"""
from typing import List
from sentence_transformers import SentenceTransformer
from config.settings import get_config
from app.utils.logger import setup_logger
from app.utils.exceptions import ModelNotFoundError

logger = setup_logger(__name__)
config = get_config()


class EmbeddingService:
    """Service de gestion des embeddings"""
    
    def __init__(self):
        self._model = None
    
    @property
    def model(self) -> SentenceTransformer:
        """
        Lazy loading du modèle NLP.
        Le modèle n'est chargé que lors de la première utilisation.
        """
        if self._model is None:
            logger.info(f"Chargement du modèle NLP: {config.ML_MODEL_NAME}")
            try:
                self._model = SentenceTransformer(config.ML_MODEL_NAME)
                logger.info("Modèle NLP chargé avec succès")
            except Exception as e:
                logger.error(f"Erreur lors du chargement du modèle: {str(e)}")
                raise ModelNotFoundError(config.ML_MODEL_NAME)
        return self._model
    
    def encode_text(self, text: str) -> List[float]:
        """
        Vectorise un texte en utilisant le modèle.
        
        Args:
            text: Texte à vectoriser
            
        Returns:
            Vecteur d'embeddings (liste de floats)
        """
        if not text or not text.strip():
            raise ValueError("Le texte ne peut pas être vide")
        
        logger.debug(f"Vectorisation de texte ({len(text)} caractères)")
        vector = self.model.encode([text])[0]
        return vector.tolist()
    
    def encode_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Vectorise plusieurs textes en batch (plus efficace).
        
        Args:
            texts: Liste de textes à vectoriser
            
        Returns:
            Liste de vecteurs
        """
        if not texts:
            raise ValueError("La liste de textes ne peut pas être vide")
        
        logger.debug(f"Vectorisation batch de {len(texts)} textes")
        vectors = self.model.encode(texts)
        return [v.tolist() for v in vectors]
    
    def build_profile_text(
        self,
        bac: str = None,
        moyenne: float = None,
        filiere: str = None,
        region: str = None,
        budget: int = None,
        logement: bool = False,
        mode: str = None
    ) -> str:
        """
        Construit un texte de profil à partir des données structurées.
        
        Args:
            bac: Type de baccalauréat
            moyenne: Moyenne du bac
            filiere: Filière souhaitée
            region: Région préférée
            budget: Budget annuel
            logement: Besoin de logement
            mode: Mode d'apprentissage
            
        Returns:
            Texte de profil structuré
        """
        parts = []
        
        if bac and moyenne:
            parts.append(f"Bac {bac} avec moyenne {moyenne}/20")
        elif bac:
            parts.append(f"Bac {bac}")
        
        if filiere:
            parts.append(f"souhaite étudier {filiere}")
        
        if budget:
            parts.append(f"Budget maximum {budget} FCFA par an")
        
        if region:
            parts.append(f"préfère étudier à {region}")
        
        if logement:
            parts.append("Besoin de logement sur le campus")
        
        if mode:
            parts.append(f"Mode d'apprentissage: {mode}")
        
        profile_text = ". ".join(parts) + "."
        return profile_text


# Instance singleton du service
_embedding_service = None

def get_embedding_service() -> EmbeddingService:
    """Retourne l'instance singleton du service d'embeddings"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
