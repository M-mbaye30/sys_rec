"""
Configuration centralisée de l'application.
Charge les variables d'environnement et fournit des paramètres par défaut.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Répertoire racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Configuration de base de l'application"""
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost/recsys')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', 10))
    SQLALCHEMY_MAX_OVERFLOW = int(os.getenv('DB_MAX_OVERFLOW', 20))
    
    # Redis
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    REDIS_ENABLED = os.getenv('REDIS_ENABLED', 'true').lower() == 'true'
    CACHE_TTL = int(os.getenv('CACHE_TTL', 3600))  # 1 heure par défaut
    
    # ML Models
    ML_MODEL_NAME = os.getenv(
        'ML_MODEL_NAME',
        'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
    )
    SURPRISE_MODEL_PATH = BASE_DIR / os.getenv('SURPRISE_MODEL_PATH', 'data/models/modele_surprise_2025.pkl')
    
    # App
    APP_ENV = os.getenv('APP_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    API_PORT = int(os.getenv('API_PORT', 5000))
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = os.getenv('LOG_FORMAT', 'json')
    LOG_FILE = BASE_DIR / os.getenv('LOG_FILE', 'logs/app.log')
    
    # pgvector
    PGVECTOR_HNSW_M = int(os.getenv('PGVECTOR_HNSW_M', 16))
    PGVECTOR_HNSW_EF_CONSTRUCTION = int(os.getenv('PGVECTOR_HNSW_EF_CONSTRUCTION', 64))
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5173').split(',')
    
    # Upload
    MAX_UPLOAD_SIZE = int(os.getenv('MAX_UPLOAD_SIZE', 10485760))  # 10MB
    
    # Recommendation
    DEFAULT_RECOMMENDATION_LIMIT = 5
    HYBRID_CONTENT_WEIGHT = 0.6  # Poids du content-based
    HYBRID_COLLAB_WEIGHT = 0.4   # Poids du collaboratif
    
    # Bonus scoring
    BONUS_FILIERE_EXACT = 0.30
    BONUS_FILIERE_SYNONYME = 0.15
    BONUS_REGION = 0.08
    BONUS_PUBLIC = 0.03


class DevelopmentConfig(Config):
    """Configuration pour le développement"""
    DEBUG = True


class ProductionConfig(Config):
    """Configuration pour la production"""
    DEBUG = False
    # En production, SECRET_KEY doit être définie dans les variables d'environnement
    

class TestingConfig(Config):
    """Configuration pour les tests"""
    TESTING = True
    DATABASE_URL = 'postgresql://postgres:postgres@localhost/recsys_test'
    REDIS_ENABLED = False


# Sélection de la configuration selon l'environnement
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config():
    """Retourne la configuration appropriée selon l'environnement"""
    env = os.getenv('APP_ENV', 'development')
    return config_by_name.get(env, DevelopmentConfig)
