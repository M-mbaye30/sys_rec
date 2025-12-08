"""
Gestion des sessions de base de données pour FastAPI.
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from contextlib import contextmanager
import sys
import os
from pathlib import Path
import logging

# Ajouter le path parent pour importer models et config
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models import db
from config.settings import get_config

config = get_config()

# Créer le moteur SQLAlchemy
engine = create_engine(
    config.DATABASE_URL,
    pool_size=config.SQLALCHEMY_POOL_SIZE,
    max_overflow=config.SQLALCHEMY_MAX_OVERFLOW,
    pool_pre_ping=True,  # Vérifie la connexion avant utilisation
    echo=False  # Mettre à True pour debug SQL
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency pour FastAPI qui fournit une session DB.
    Utilisé avec Depends() dans les routes.
    
    Exemple:
        @router.get("/universities")
        def get_universities(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """
    Context manager pour utilisation hors FastAPI.
    
    Exemple:
        with get_db_context() as db:
            universities = db.query(University).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialise la base de données (crée les tables si nécessaire).
    """
    from app.models import Base
    Base.metadata.create_all(bind=engine)


def check_db_connection() -> bool:
    """
    Vérifie que la connexion à la base de données fonctionne.
    
    Returns:
        True si la connexion est OK, False sinon
    """
    try:
        with get_db_context() as db:
            db.execute(text("SELECT 1"))
        return True
    except Exception as e:
        # Log the actual error for debugging
        logger = logging.getLogger(__name__)
        logger.error(f"Database connection error: {str(e)}", exc_info=True)
        return False
