from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models import Feedback, University

def test_submit_feedback(client: TestClient, db_session: Session):
    # Créer une université factice
    univ = University(
        nom="Test Univ Feedback",
        region="Dakar",
        filiere="Informatique",
        cout_annuel=500000,
        taux_reussite=0.8,
        capacite_logement=100
    )
    db_session.add(univ)
    db_session.commit()
    db_session.refresh(univ)

    # Soumettre un feedback
    response = client.post(
        "/api/v1/recommendations/feedback",
        json={
            "university_id": univ.id,
            "action": "like",
            "student_id": 123
        }
    )
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    
    # Vérifier en base
    feedback = db_session.query(Feedback).filter_by(university_id=univ.id).first()
    assert feedback is not None
    assert feedback.action == "like"
    assert feedback.student_id == 123

def test_submit_feedback_invalid_action(client: TestClient):
    response = client.post(
        "/api/v1/recommendations/feedback",
        json={
            "university_id": 1,
            "action": "invalid_action"
        }
    )
    assert response.status_code == 422
