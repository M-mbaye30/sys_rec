"""
Router FastAPI pour les health checks.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict

from app.database import get_db, check_db_connection
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


class HealthStatus(BaseModel):
    """Statut de santé du service"""
    status: str
    database: str
    message: str = ""


@router.get("/", response_model=HealthStatus)
def health_check():
    """
    Health check global de l'application.
    
    Returns:
        Statut de santé de l'application
    """
    db_status = "connected" if check_db_connection() else "disconnected"
    
    overall_status = "healthy" if db_status == "connected" else "unhealthy"
    
    return HealthStatus(
        status=overall_status,
        database=db_status,
        message="API opérationnelle" if overall_status == "healthy" else "Problème de connexion DB"
    )


@router.get("/db", response_model=Dict[str, str])
def health_check_database(db: Session = Depends(get_db)):
    """
    Health check spécifique pour la base de données.
    
    Returns:
        Statut de la connexion DB avec détails
    """
    try:
        # Tester une requête simple
        db.execute("SELECT 1")
        
        # Compter les universités et étudiants
        from app.models import University, Student
        univ_count = db.query(University).count()
        student_count = db.query(Student).count()
        
        return {
            "status": "connected",
            "universities": str(univ_count),
            "students": str(student_count),
            "message": "Base de données opérationnelle"
        }
        
    except Exception as e:
        logger.error(f"DB health check failed: {str(e)}")
        return {
            "status": "error",
            "message": f"Erreur: {str(e)}"
        }


@router.get("/redis")
def health_check_redis():
    """
    Health check pour Redis (si activé).
    
    Returns:
        Statut de la connexion Redis
    """
    try:
        from config.settings import get_config
        config = get_config()
        
        if not config.REDIS_ENABLED:
            return {
                "status": "disabled",
                "message": "Redis n'est pas activé"
            }
        
        import redis
        r = redis.from_url(config.REDIS_URL)
        r.ping()
        
        # Stats basiques
        info = r.info('stats')
        
        return {
            "status": "connected",
            "total_connections": str(info.get('total_connections_received', 0)),
            "total_commands": str(info.get('total_commands_processed', 0)),
            "message": "Redis opérationnel"
        }
        
    except ImportError:
        return {
            "status": "not_installed",
            "message": "Module Redis non installé"
        }
    except Exception as e:
        logger.error(f"Redis health check failed: {str(e)}")
        return {
            "status": "error",
            "message": f"Erreur: {str(e)}"
        }
