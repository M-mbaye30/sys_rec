"""
Service de recommandation d'universités.
Implémente l'algorithme hybride (content-based + collaboratif).
"""
import numpy as np
import joblib
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session

from config.settings import get_config
from app.repositories.university_repository import UniversityRepository
from app.repositories.student_repository import StudentRepository
from app.services.embedding_service import get_embedding_service
from app.services.student_service import StudentService
from app.models import Feedback
from app.schemas.recommendation_schemas import (
    UniversityRecommendation,
    BonusDetails,
    ContextExtracted
)
from app.schemas.feedback_schemas import FeedbackCreate
from app.utils.logger import setup_logger, log_performance
from app.utils.exceptions import RecommendationError, ModelNotFoundError

logger = setup_logger(__name__)
config = get_config()


class RecommendationService:
    """Service de génération de recommandations"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self.university_repo = UniversityRepository(db_session)
        self.student_repo = StudentRepository(db_session)
        self.embedding_service = get_embedding_service()
        self._surprise_model = None
    
    @property
    def surprise_model(self):
        """Lazy loading du modèle Surprise"""
        if self._surprise_model is None:
            try:
                logger.info(f"Chargement du modèle Surprise: {config.SURPRISE_MODEL_PATH}")
                self._surprise_model = joblib.load(config.SURPRISE_MODEL_PATH)
                logger.info("Modèle Surprise chargé avec succès")
            except Exception as e:
                logger.error(f"Erreur lors du chargement du modèle Surprise: {str(e)}")
                raise ModelNotFoundError(str(config.SURPRISE_MODEL_PATH))
        return self._surprise_model
    
    @log_performance
    def generate_recommendations(
        self,
        user_text: str = None,
        structured_data: dict = None,
        limit: int = 5,
        include_details: bool = True
    ) -> Tuple[List[UniversityRecommendation], ContextExtracted, str]:
        """
        Génère des recommandations d'universités.
        
        Args:
            user_text: Texte libre du profil
            structured_data: Données structurées du profil
            limit: Nombre de recommandations
            include_details: Inclure les détails de scoring
            
        Returns:
            Tuple (recommendations, context_extracted, profile_text)
        """
        # 1. Extraction du contexte
        context = self._extract_and_merge_context(user_text, structured_data)
        profile_text = self._build_profile_text(context)
        
        # 2. Vectorisation du profil
        user_vector = self.embedding_service.encode_text(profile_text)
        
        # 3. Recherche hybride
        recommendations = self._hybrid_search(
            user_vector=user_vector,
            context=context,
            limit=limit * 4,  # On prend plus pour avoir de la marge après filtres
            include_details=include_details
        )
        
        # 4. Appliquer les filtres et retourner top N
        filtered = self._apply_hard_filters(recommendations, context)
        top_recommendations = filtered[:limit]
        
        # 5. Créer le contexte extrait pour la réponse
        context_extracted = ContextExtracted(**context)
        
        logger.info(f"Génération de {len(top_recommendations)} recommandations terminée")
        return top_recommendations, context_extracted, profile_text
    
    def _extract_and_merge_context(
        self,
        user_text: str = None,
        structured_data: dict = None
    ) -> Dict:
        """Extrait et fusionne le contexte depuis texte libre et données structurées"""
        context = {}
        
        # Extraction depuis texte libre si fourni
        if user_text:
            context = StudentService.extract_context_from_text(user_text)
        
        # Fusionner avec les données structurées (priorité aux données structurées)
        if structured_data:
            context['type_bac'] = structured_data.get('bac') or context.get('type_bac')
            context['moyenne_bac'] = structured_data.get('moyenne') or context.get('moyenne_bac')
            context['filiere'] = structured_data.get('filiere') or context.get('filiere')
            context['budget'] = structured_data.get('budget') or context.get('budget')
            context['region_preferee'] = structured_data.get('region') or context.get('region_preferee')
            context['besoin_logement'] = structured_data.get('logement', context.get('besoin_logement', False))
            context['besoin_logement'] = structured_data.get('logement', context.get('besoin_logement', False))
            context['mode_apprentissage'] = structured_data.get('mode') or context.get('mode_apprentissage')
            context['criteria_weights'] = structured_data.get('criteria_weights', {})
        
        # Valeurs par défaut
        if not context.get('type_bac'):
            context['type_bac'] = 'S'
        if not context.get('moyenne_bac'):
            context['moyenne_bac'] = 12
        if not context.get('filiere'):
            context['filiere'] = 'Non spécifié'
        if not context.get('budget'):
            context['budget'] = 500000
        if not context.get('region_preferee'):
            context['region_preferee'] = 'Dakar'
        if 'besoin_logement' not in context:
            context['besoin_logement'] = False
        
        return context
    
    def _build_profile_text(self, context: Dict) -> str:
        """Construit un texte de profil depuis le contexte"""
        return self.embedding_service.build_profile_text(
            bac=context.get('type_bac'),
            moyenne=context.get('moyenne_bac'),
            filiere=context.get('filiere'),
            region=context.get('region_preferee'),
            budget=context.get('budget'),
            logement=context.get('besoin_logement'),
            mode=context.get('mode_apprentissage')
        )
    
    @log_performance
    def _hybrid_search(
        self,
        user_vector: List[float],
        context: Dict,
        limit: int,
        include_details: bool
    ) -> List[UniversityRecommendation]:
        """
        Recherche hybride combinant content-based et collaboratif.
        """
        # 1. Score content-based via pgvector
        filters = {
            'budget': context.get('budget'),
            'region': context.get('region_preferee'),
            'logement': context.get('besoin_logement')
        }
        
        universities_with_distance = self.university_repo.find_similar_by_vector(
            vector=user_vector,
            limit=limit,
            filters=filters
        )
        
        if not universities_with_distance:
            logger.warning("Aucune université trouvée avec les filtres")
            return []
        
        # 2. Score collaboratif (top 5 étudiants similaires)
        collab_scores = self._get_collaborative_scores(user_vector, universities_with_distance)
        
        # 3. Combinaison et scoring
        recommendations = []
        for university, distance in universities_with_distance:
            # Convertir distance en similarité (1 - distance)
            content_score = 1 - distance
            
            # Score collaboratif
            collab_score = collab_scores.get(university.id, 0.5)  # 0.5 par défaut
            
            # Score hybride de base
            score_base = (
                config.HYBRID_CONTENT_WEIGHT * content_score +
                config.HYBRID_COLLAB_WEIGHT * collab_score
            )
            
            # Récupérer les poids (défaut 1.0 si non spécifié)
            weights = context.get('criteria_weights', {})
            w_filiere = weights.get('filiere', 1.0)
            w_region = weights.get('region', 1.0)
            w_budget = weights.get('budget', 1.0)
            
            # Calcul des bonus pondérés
            bonus_filiere = self._calculate_filiere_bonus(university.filiere, context.get('filiere')) * w_filiere
            bonus_region = (config.BONUS_REGION if university.localisation == context.get('region_preferee') else 0) * w_region
            
            # Bonus public / budget pondéré
            is_public_bonus = (university.type_etablissement == 'Public' and context.get('budget', 1000000) < 500000)
            bonus_public = (config.BONUS_PUBLIC if is_public_bonus else 0) * w_budget
            
            # Score final
            score_final = score_base + bonus_filiere + bonus_region + bonus_public
            
            # Générer l'explication
            explanation = self._generate_explanation(
                university=university,
                score_base=score_base,
                bonus_filiere=bonus_filiere,
                bonus_region=bonus_region,
                bonus_public=bonus_public,
                context=context
            )
            
            # Créer la recommandation
            rec = UniversityRecommendation(
                id=university.id,
                nom=university.nom,
                faculte=university.faculte,
                filiere=university.filiere,
                localisation=university.localisation,
                cout=university.cout_annuel,
                capacite_logement=university.capacite_logement,
                criteres_admission=university.criteres_admission,
                type=university.type_etablissement,
                classement=university.classement,
                score=score_final,
                explanation=explanation,
                bonus_details=BonusDetails(
                    score_base=score_base,
                    bonus_filiere=bonus_filiere,
                    bonus_region=bonus_region,
                    bonus_public=bonus_public
                ) if include_details else None
            )
            recommendations.append(rec)
        
        # Trier par score final
        recommendations.sort(key=lambda x: x.score, reverse=True)
        return recommendations
    
    def _get_collaborative_scores(
        self,
        user_vector: List[float],
        universities: List[Tuple]
    ) -> Dict[int, float]:
        """Calcule les scores collaboratifs via Surprise"""
        try:
            # Trouver les 5 étudiants les plus similaires
            similar_students = self.student_repo.find_similar_by_vector(user_vector, limit=5)
            
            if not similar_students:
                logger.warning("Aucun étudiant similaire trouvé")
                return {}
            
            # Calculer les scores collaboratifs
            collab_scores = {}
            for university, _ in universities:
                total_score = 0
                for student_id, _ in similar_students:
                    # Prédiction Surprise
                    pred = self.surprise_model.predict(student_id, university.id).est
                    total_score += pred
                
                # Moyenne des scores
                avg_score = total_score / len(similar_students)
                # Normaliser entre 0 et 1 (supposant que Surprise retourne des scores entre 0 et 5)
                collab_scores[university.id] = avg_score / 5.0
            
            return collab_scores
            
        except Exception as e:
            logger.error(f"Erreur lors du calcul des scores collaboratifs: {str(e)}")
            # Retourner des scores neutres en cas d'erreur
            return {univ.id: 0.5 for univ, _ in universities}
    
    def _calculate_filiere_bonus(self, university_filiere: str, user_filiere: str) -> float:
        """Calcule le bonus de filière"""
        if not user_filiere or user_filiere == 'Non spécifié':
            return 0.0
        
        university_filiere_lower = university_filiere.lower()
        user_filiere_lower = user_filiere.lower()
        
        # Match exact
        if user_filiere_lower in university_filiere_lower or university_filiere_lower in user_filiere_lower:
            return config.BONUS_FILIERE_EXACT
        
        # Synonymes/domaines proches
        synonymes = {
            'informatique': ['info', 'it', 'système', 'réseau', 'logiciel', 'programmation'],
            'médecine': ['santé', 'médical', 'soin', 'clinique'],
            'droit': ['juridique', 'justice', 'law'],
            'économie': ['éco', 'gestion', 'commerce', 'business'],
            'ingénierie': ['ingénieur', 'génie', 'engineering'],
        }
        
        for key, syns in synonymes.items():
            if user_filiere_lower == key or user_filiere_lower in syns:
                if any(syn in university_filiere_lower for syn in syns):
                    return config.BONUS_FILIERE_SYNONYME
        
        return 0.0
    
    def _apply_hard_filters(
        self,
        recommendations: List[UniversityRecommendation],
        context: Dict
    ) -> List[UniversityRecommendation]:
        """Applique les filtres durs (budget max, etc.)"""
        filtered = []
        budget = context.get('budget', 1000000)
        budget_max = budget * 1.5
        
        for rec in recommendations:
            # Filtre budget
            if rec.cout > budget_max:
                continue
            
            # Filtre logement
            if context.get('besoin_logement') and rec.capacite_logement < 1000:
                continue
            
            filtered.append(rec)
        
        return filtered

    def _generate_explanation(
        self,
        university,
        score_base: float,
        bonus_filiere: float,
        bonus_region: float,
        bonus_public: float,
        context: Dict
    ) -> str:
        """Génère une explication en langage naturel pour la recommandation"""
        reasons = []
        
        # 1. Filière (Critère le plus important)
        if bonus_filiere > 0:
            if bonus_filiere >= config.BONUS_FILIERE_EXACT:
                reasons.append(f"propose exactement votre filière cible ({university.filiere})")
            else:
                reasons.append(f"propose une formation dans votre domaine ({university.filiere})")
        
        # 2. Localisation
        if bonus_region > 0:
            reasons.append(f"est située dans votre région préférée ({university.localisation})")
        
        # 3. Budget / Type
        if bonus_public > 0:
            reasons.append("correspond à votre budget (établissement public)")
        elif university.cout_annuel <= context.get('budget', 0):
            reasons.append("rentre dans votre budget")
            
        # 4. Logement
        if context.get('besoin_logement') and university.capacite_logement > 1000:
            reasons.append("dispose d'une grande capacité d'accueil en logement")
            
        # Construction de la phrase
        if not reasons:
            return "Correspond globalement à votre profil académique."
            
        explanation = f"Cette université {reasons[0]}"
        if len(reasons) > 1:
            explanation += f", {', '.join(reasons[1:-1])} et {reasons[-1]}" if len(reasons) > 2 else f" et {reasons[1]}"
        explanation += "."
        
        
        return explanation.capitalize()

    def submit_feedback(self, feedback_data: FeedbackCreate) -> Feedback:
        """Enregistre un feedback utilisateur"""
        feedback = Feedback(
            university_id=feedback_data.university_id,
            action=feedback_data.action,
            student_id=feedback_data.student_id
        )
        self.db.add(feedback)
        self.db.commit()
        self.db.refresh(feedback)
        return feedback
