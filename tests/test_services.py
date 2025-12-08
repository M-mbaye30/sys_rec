import pytest
from unittest.mock import MagicMock, patch
from app.services.recommendation_service import RecommendationService
from app.schemas.recommendation_schemas import UniversityRecommendation

@pytest.fixture
def mock_db_session():
    return MagicMock()

@pytest.fixture
def mock_university_repo():
    with patch('app.services.recommendation_service.UniversityRepository') as mock:
        yield mock.return_value

@pytest.fixture
def mock_student_repo():
    with patch('app.services.recommendation_service.StudentRepository') as mock:
        yield mock.return_value

@pytest.fixture
def mock_embedding_service():
    with patch('app.services.recommendation_service.get_embedding_service') as mock:
        yield mock.return_value

@pytest.fixture
def recommendation_service(mock_db_session, mock_university_repo, mock_student_repo, mock_embedding_service):
    return RecommendationService(mock_db_session)

def test_generate_recommendations_success(recommendation_service, mock_university_repo, mock_embedding_service):
    # Arrange
    user_text = "Je veux étudier l'informatique à Dakar"
    mock_embedding_service.encode_text.return_value = [0.1] * 384
    
    # Mock universities found
    mock_univ = MagicMock()
    mock_univ.id = 1
    mock_univ.nom = "UCAD"
    mock_univ.faculte = "FST"
    mock_univ.filiere = "Informatique"
    mock_univ.localisation = "Dakar"
    mock_univ.cout_annuel = 100000
    mock_univ.capacite_logement = 2000
    mock_univ.type_etablissement = "Public"
    mock_univ.criteres_admission = "Bac S"
    mock_univ.classement = 1
    
    mock_university_repo.find_similar_by_vector.return_value = [(mock_univ, 0.1)] # (univ, distance)
    
    # Mock collaborative scores to avoid Surprise model loading
    with patch.object(recommendation_service, '_get_collaborative_scores', return_value={1: 0.8}):
        # Act
        recs, context, profile_text = recommendation_service.generate_recommendations(
            user_text=user_text,
            limit=5
        )
    
    # Assert
    assert len(recs) == 1
    assert recs[0].nom == "UCAD"
    assert recs[0].score > 0
    assert context.filiere == "Informatique" # Extracted from text (mocked behavior usually, but here relies on logic)

def test_generate_recommendations_filters(recommendation_service, mock_university_repo, mock_embedding_service):
    # Arrange
    structured_data = {'budget': 100000}
    mock_embedding_service.encode_text.return_value = [0.1] * 384
    
    # Mock universities (one expensive, one cheap)
    univ_cheap = MagicMock()
    univ_cheap.id = 1
    univ_cheap.nom = "Cheap Univ"
    univ_cheap.faculte = "FST"
    univ_cheap.filiere = "Info"
    univ_cheap.localisation = "Dakar"
    univ_cheap.cout_annuel = 50000
    univ_cheap.capacite_logement = 2000
    univ_cheap.type_etablissement = "Public"
    univ_cheap.criteres_admission = "Bac"
    univ_cheap.classement = 1

    univ_expensive = MagicMock()
    univ_expensive.id = 2
    univ_expensive.nom = "Expensive Univ"
    univ_expensive.faculte = "FST"
    univ_expensive.filiere = "Info"
    univ_expensive.localisation = "Dakar"
    univ_expensive.cout_annuel = 500000 # > 1.5 * 100000
    univ_expensive.capacite_logement = 2000
    univ_expensive.type_etablissement = "Privé"
    univ_expensive.criteres_admission = "Bac"
    univ_expensive.classement = 2
    
    mock_university_repo.find_similar_by_vector.return_value = [
        (univ_cheap, 0.1),
        (univ_expensive, 0.1)
    ]
    
    with patch.object(recommendation_service, '_get_collaborative_scores', return_value={1: 0.5, 2: 0.5}):
        # Act
        recs, _, _ = recommendation_service.generate_recommendations(
            structured_data=structured_data,
            limit=5
        )
    
    # Assert
    assert len(recs) == 1
    assert recs[0].id == 1
