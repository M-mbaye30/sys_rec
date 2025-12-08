"""
Système de logging professionnel avec support JSON et fichiers rotatifs.
"""
import logging
import json
import sys
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler
from config.settings import get_config

config = get_config()


class JSONFormatter(logging.Formatter):
    """Formateur JSON pour les logs structurés"""
    
    def format(self, record):
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Ajouter les informations d'exception si présentes
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # Ajouter les champs personnalisés
        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id
        if hasattr(record, 'request_id'):
            log_data['request_id'] = record.request_id
            
        return json.dumps(log_data, ensure_ascii=False)


def setup_logger(name: str = None) -> logging.Logger:
    """
    Configure et retourne un logger.
    
    Args:
        name: Nom du logger. Si None, utilise le logger racine.
        
    Returns:
        Logger configuré
    """
    logger = logging.getLogger(name)
    
    # Éviter de reconfigurer si déjà fait
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, config.LOG_LEVEL))
    
    # Handler pour la console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    
    # Format selon la configuration
    if config.LOG_FORMAT == 'json':
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Handler pour fichier (avec rotation)
    if config.LOG_FILE:
        # Créer le dossier si nécessaire
        log_dir = Path(config.LOG_FILE).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        file_handler = RotatingFileHandler(
            config.LOG_FILE,
            maxBytes=10485760,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


# Logger par défaut de l'application
app_logger = setup_logger('recsys')


def log_request(func):
    """Décorateur pour logger les requêtes API"""
    def wrapper(*args, **kwargs):
        logger = setup_logger(func.__module__)
        logger.info(f"Appel de {func.__name__} avec args={args}, kwargs={kwargs}")
        try:
            result = func(*args, **kwargs)
            logger.info(f"{func.__name__} terminé avec succès")
            return result
        except Exception as e:
            logger.error(f"Erreur dans {func.__name__}: {str(e)}", exc_info=True)
            raise
    return wrapper


def log_performance(func):
    """Décorateur pour mesurer et logger les performances"""
    import time
    
    def wrapper(*args, **kwargs):
        logger = setup_logger(func.__module__)
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.info(f"{func.__name__} exécuté en {elapsed:.3f}s")
            return result
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"{func.__name__} a échoué après {elapsed:.3f}s: {str(e)}")
            raise
            
    return wrapper
