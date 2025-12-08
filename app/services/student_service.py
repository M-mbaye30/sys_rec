"""
Service pour gérer les profils étudiants et l'extraction de contexte.
"""
import re
from typing import Dict, Optional
from io import BytesIO
from PyPDF2 import PdfReader

from app.utils.logger import setup_logger
from app.utils.exceptions import PDFExtractionError, ValidationError

logger = setup_logger(__name__)


# Dictionnaire des régions du Sénégal
REGIONS = {
    'dakar': 'Dakar',
    'thiès': 'Thiès', 'thies': 'Thiès',
    'saint-louis': 'Saint-Louis', 'saint louis': 'Saint-Louis',
    'kaolack': 'Kaolack',
    'ziguinchor': 'Ziguinchor',
    'diourbel': 'Diourbel',
    'louga': 'Louga',
    'fatick': 'Fatick',
    'kolda': 'Kolda',
    'tambacounda': 'Tambacounda',
    'sédhiou': 'Sédhiou', 'sedhiou': 'Sédhiou',
    'matam': 'Matam',
    'kaffrine': 'Kaffrine',
    'kédougou': 'Kédougou', 'kedougou': 'Kédougou',
    'bambey': 'Bambey',
}


class StudentService:
    """Service pour la gestion des profils étudiants"""
    
    @staticmethod
    def extract_context_from_text(text: str) -> Dict[str, any]:
        """
        Extrait les variables sociales et contextuelles du texte libre.
        
        Args:
            text: Texte libre décrivant le profil étudiant
            
        Returns:
            Dictionnaire contenant le contexte extrait
        """
        text_lower = text.lower()
        context = {
            'region_preferee': None,
            'mode_apprentissage': None,
            'besoin_logement': False,
            'budget': None,
            'filiere': None,
            'type_bac': None,
            'moyenne_bac': None
        }
        
        # Extraction de la région
        for key, value in REGIONS.items():
            if key in text_lower:
                context['region_preferee'] = value
                break
        
        # Mode d'apprentissage
        if any(word in text_lower for word in ['distance', 'en ligne', 'online']):
            context['mode_apprentissage'] = 'Distance'
        elif any(word in text_lower for word in ['présentiel', 'presentiel', 'sur place']):
            context['mode_apprentissage'] = 'Présentiel'
        
        # Besoin de logement
        if any(word in text_lower for word in ['logement', 'chambre', 'résidence', 'cité', 'campus']):
            context['besoin_logement'] = True
        
        # Budget
        budget_pattern = r'(\d+[\s,.]?\d*)\s*(?:fcfa|cfa|francs?|f\s*cfa)'
        budget_match = re.search(budget_pattern, text_lower)
        if budget_match:
            budget_str = budget_match.group(1).replace('.', '').replace(',', '').replace(' ', '')
            try:
                context['budget'] = int(budget_str)
            except ValueError:
                logger.warning(f"Impossible de convertir le budget: {budget_str}")
        
        # Type de Bac
        bac_pattern = r'bac\s+([slSLT]|steg|STEG|G)'
        bac_match = re.search(bac_pattern, text, re.IGNORECASE)
        if bac_match:
            context['type_bac'] = bac_match.group(1).upper()
        
        # Moyenne
        moyenne_pattern = r'moyenne\s+(\d+(?:[.,]\d+)?)|(\\d+(?:[.,]\d+)?)/20'
        moyenne_match = re.search(moyenne_pattern, text_lower)
        if moyenne_match:
            moyenne_str = moyenne_match.group(1) or moyenne_match.group(2)
            try:
                context['moyenne_bac'] = float(moyenne_str.replace(',', '.'))
            except ValueError:
                logger.warning(f"Impossible de convertir la moyenne: {moyenne_str}")
        
        # Filière
        filieres_keywords = {
            'informatique': 'Informatique',
            'médecine': 'Médecine', 'medecine': 'Médecine', 'santé': 'Médecine',
            'droit': 'Droit',
            'économie': 'Économie', 'economie': 'Économie', 'gestion': 'Gestion',
            'finance': 'Finance',
            'ingénieur': 'Ingénierie', 'ingenieur': 'Ingénierie', 'ingénierie': 'Ingénierie',
            'lettres': 'Lettres', 'langue': 'Lettres',
            'biologie': 'Biologie', 'sciences de la vie': 'Biologie',
            'mathématiques': 'Mathématiques', 'mathematiques': 'Mathématiques', 'maths': 'Mathématiques',
            'physique': 'Physique', 'chimie': 'Chimie',
            'journalisme': 'Journalisme', 'communication': 'Communication',
            'agriculture': 'Agriculture', 'agronomie': 'Agronomie',
            'architecture': 'Architecture',
            'sociologie': 'Sociologie', 'psychologie': 'Psychologie',
            'histoire': 'Histoire', 'géographie': 'Géographie',
        }
        
        for keyword, filiere in filieres_keywords.items():
            if keyword in text_lower:
                context['filiere'] = filiere
                break
        
        logger.debug(f"Contexte extrait: {context}")
        return context
    
    @staticmethod
    def extract_text_from_pdf(pdf_bytes: bytes) -> str:
        """
        Extrait le texte d'un fichier PDF.
        
        Args:
            pdf_bytes: Contenu du PDF en bytes
            
        Returns:
            Texte extrait du PDF
            
        Raises:
            PDFExtractionError: Si l'extraction échoue
        """
        try:
            pdf_reader = PdfReader(BytesIO(pdf_bytes))
            logger.info(f"PDF ouvert, nombre de pages: {len(pdf_reader.pages)}")
            
            extracted_text = ""
            for i, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                logger.debug(f"Page {i+1}: {len(page_text)} caractères extraits")
                extracted_text += page_text + "\n"
            
            logger.info(f"Total texte extrait: {len(extracted_text)} caractères")
            
            if not extracted_text.strip():
                raise PDFExtractionError("Impossible d'extraire du texte du PDF (fichier vide ou image)")
            
            return extracted_text
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction PDF: {str(e)}")
            raise PDFExtractionError(f"Erreur lors de la lecture du PDF: {str(e)}")
    
    @staticmethod
    def validate_profile_data(
        bac: Optional[str] = None,
        moyenne: Optional[float] = None,
        budget: Optional[int] = None
    ) -> None:
        """
        Valide les données de profil.
        
        Args:
            bac: Type de bac
            moyenne: Moyenne du bac
            budget: Budget annuel
            
        Raises:
            ValidationError: Si les données sont invalides
        """
        if moyenne is not None and (moyenne < 0 or moyenne > 20):
            raise ValidationError("La moyenne doit être entre 0 et 20", field="moyenne")
        
        if budget is not None and budget < 0:
            raise ValidationError("Le budget doit être positif", field="budget")
        
        if bac is not None:
            valid_bacs = ['S', 'L', 'T', 'STEG', 'G']
            if bac.upper() not in valid_bacs:
                raise ValidationError(
                    f"Type de bac invalide. Doit être parmi: {', '.join(valid_bacs)}",
                    field="bac"
                )
