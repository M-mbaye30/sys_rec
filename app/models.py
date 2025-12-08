from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float, Text, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func
from datetime import datetime
from pgvector.sqlalchemy import Vector

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

class University(db.Model):
    __tablename__ = 'universities'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(200), nullable=False)
    faculte: Mapped[str] = mapped_column(String(200))
    filiere: Mapped[str] = mapped_column(String(200))
    localisation: Mapped[str] = mapped_column(String(100))
    cout_annuel: Mapped[int] = mapped_column(Integer)
    capacite_logement: Mapped[int] = mapped_column(Integer)
    criteres_admission: Mapped[str] = mapped_column(Text)
    type_etablissement: Mapped[str] = mapped_column(String(50)) # Public/Privé
    classement: Mapped[int] = mapped_column(Integer, nullable=True)
    
    # Stockage optimisé avec pgvector (dimension 384 pour MiniLM-L12-v2)
    offre_vector: Mapped[list] = mapped_column(Vector(384))
    
    def to_dict(self):
        return {
            "id": self.id,
            "nom": self.nom,
            "faculte": self.faculte,
            "filiere": self.filiere,
            "localisation": self.localisation,
            "cout": self.cout_annuel,
            "capacite_logement": self.capacite_logement,
            "criteres_admission": self.criteres_admission,
            "type": self.type_etablissement,
            "classement": self.classement
        }

class Student(db.Model):
    __tablename__ = 'students'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(200))
    type_bac: Mapped[str] = mapped_column(String(50))
    moyenne_bac: Mapped[float] = mapped_column(Float)
    budget: Mapped[int] = mapped_column(Integer)
    filiere_souhaitee_1: Mapped[str] = mapped_column(String(200))
    filiere_souhaitee_2: Mapped[str] = mapped_column(String(200))
    
    # Stockage optimisé avec pgvector
    profil_vector: Mapped[list] = mapped_column(Vector(384))

class Feedback(db.Model):
    __tablename__ = 'feedback'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(Integer, nullable=True) # Nullable pour les utilisateurs anonymes
    university_id: Mapped[int] = mapped_column(ForeignKey('universities.id'))
    action: Mapped[str] = mapped_column(String(10)) # 'like' ou 'dislike'
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=func.now())
