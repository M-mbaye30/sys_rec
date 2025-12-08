"""
Application FastAPI principale pour le système de recommandation d'universités.
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import time
import sys
from pathlib import Path

# Ajouter le path parent pour imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import get_config
from app.routers import (
    recommendations_router,
    students_router,
    universities_router,
    health_router
)
from app.utils.logger import setup_logger
from app.utils.exceptions import RecSysException

# Configuration
config = get_config()
logger = setup_logger(__name__)

# Créer l'application FastAPI
app = FastAPI(
    title="API de Recommandation d'Universités - Sénégal",
    description="""
    API intelligente pour recommander des universités aux étudiants sénégalais.
    
    ## Fonctionnalités
    
    * **Recommandations intelligentes** : Algorithme hybride (content-based + collaboratif)
    * **Extraction automatique** : Analyse de texte libre ou PDF
    * **Filtrage multicritère** : Budget, localisation, filière, type d'établissement
    * **Scoring avancé** : Bonus pour correspondance de filière, région, etc.
    
    ## Technologies
    
    * pgvector pour la recherche vectorielle
    * SentenceTransformers pour les embeddings
    * Surprise pour le filtrage collaboratif
    """,
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware pour logger les requêtes
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware pour logger toutes les requêtes"""
    start_time = time.time()
    
    # Logger la requête
    logger.info(
        f"Requête reçue: {request.method} {request.url.path}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "client": request.client.host if request.client else "unknown"
        }
    )
    
    # Traiter la requête
    response = await call_next(request)
    
    # Logger la réponse
    process_time = time.time() - start_time
    logger.info(
        f"Requête terminée: {request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s",
        extra={
            "status_code": response.status_code,
            "process_time": process_time
        }
    )
    
    # Ajouter le temps de traitement dans les headers
    response.headers["X-Process-Time"] = str(process_time)
    
    return response


# Gestionnaire d'erreurs personnalisé pour les exceptions métier
@app.exception_handler(RecSysException)
async def recsys_exception_handler(request: Request, exc: RecSysException):
    """Gère les exceptions métier personnalisées"""
    logger.error(
        f"Exception métier: {exc.message}",
        extra={"exception_type": type(exc).__name__}
    )
    return JSONResponse(
        status_code=exc.code,
        content={"detail": exc.message, "type": type(exc).__name__}
    )


# Gestionnaire pour les erreurs de validation Pydantic
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Gère les erreurs de validation des données"""
    logger.warning(f"Erreur de validation: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Erreur de validation des données",
            "errors": exc.errors()
        }
    )


# Enregistrement des routers
app.include_router(recommendations_router)
app.include_router(students_router)
app.include_router(universities_router)
app.include_router(health_router)


# Route racine
@app.get("/", tags=["root"])
def read_root():
    """
    Point d'entrée de l'API.
    
    Returns:
        Informations de base sur l'API
    """
    return {
        "name": "API de Recommandation d'Universités - Sénégal",
        "version": "2.0.0",
        "status": "online",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
        "description": "API intelligente pour recommander des universités aux étudiants sénégalais"
    }


# Event handlers
@app.on_event("startup")
async def startup_event():
    """Exécuté au démarrage de l'application"""
    logger.info("🚀 Démarrage de l'API de recommandation d'universités")
    logger.info(f"Environnement: {config.APP_ENV}")
    logger.info(f"Base de données: {config.DATABASE_URL.split('@')[1] if '@' in config.DATABASE_URL else 'configured'}")
    logger.info(f"Redis: {'activé' if config.REDIS_ENABLED else 'désactivé'}")
    
    # Vérifier la connexion DB
    from app.database import check_db_connection
    if check_db_connection():
        logger.info("✅ Connexion à la base de données établie")
    else:
        logger.error("❌ Impossible de se connecter à la base de données")


@app.on_event("shutdown")
async def shutdown_event():
    """Exécuté à l'arrêt de l'application"""
    logger.info("🛑 Arrêt de l'API de recommandation d'universités")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=config.API_PORT,
        reload=config.DEBUG,
        log_level=config.LOG_LEVEL.lower()
    )
