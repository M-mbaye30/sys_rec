from pydantic import BaseModel, Field
from typing import Optional

class FeedbackCreate(BaseModel):
    """Schéma pour la soumission de feedback"""
    university_id: int = Field(..., description="ID de l'université")
    action: str = Field(..., pattern="^(like|dislike)$", description="Action: 'like' ou 'dislike'")
    student_id: Optional[int] = Field(None, description="ID de l'étudiant (optionnel)")
