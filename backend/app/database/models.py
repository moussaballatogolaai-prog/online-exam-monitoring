# database/models.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Table, Enum, Boolean
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from .db import Base
from datetime import datetime

# --- Table de liaison User <-> Evaluation ---
UserEvaluation = Table(
    'user_evaluation',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id_user'), primary_key=True),
    Column('evaluation_id', Integer, ForeignKey('evaluations.id_evaluation'), primary_key=True),
    Column('statut', String, default='inscrit')
)

# --- User ---
class User(Base):
    __tablename__ = 'users'
    id_user = Column(Integer, primary_key=True)
    nom = Column(String, nullable=False)
    matricule = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum("ADMIN", "STUDENT", name="user_role"), nullable=False)    
    face_embedding = Column(Vector(512), nullable=True)
    face_enrolled = Column(Boolean, default=False)
    is_verified = Column(Boolean, nullable=False, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship('Session', back_populates='user')
    evaluations = relationship('Evaluation', secondary=UserEvaluation, back_populates='users')

# --- Evaluation ---
class Evaluation(Base):
    __tablename__ = 'evaluations'
    id_evaluation = Column(Integer, primary_key=True)
    nom = Column(String, nullable=False)
    date = Column(DateTime, nullable=False)
    duree = Column(Integer, nullable=False)  # durée en minutes
    etat = Column(String, default='planifie')  # planifie, annulé
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship('Session', back_populates='evaluation')
    users = relationship('User', secondary=UserEvaluation, back_populates='evaluations')

# --- Session ---
class Session(Base):
    __tablename__ = 'sessions'
    id_session = Column(Integer, primary_key=True)
    id_user = Column(Integer, ForeignKey('users.id_user'))
    id_evaluation = Column(Integer, ForeignKey('evaluations.id_evaluation'))
    debut_session = Column(DateTime, default=datetime.utcnow)
    fin_session = Column(DateTime)
    etat_session = Column(String, default='active')  # active, terminee, interrompue

    user = relationship('User', back_populates='sessions')
    evaluation = relationship('Evaluation', back_populates='sessions')
    logs = relationship('Log', back_populates='session', cascade="all, delete-orphan")
    score = relationship('Score', uselist=False, back_populates='session')

# --- Log ---
class Log(Base):
    __tablename__ = 'logs'
    id_log = Column(Integer, primary_key=True)
    id_session = Column(Integer, ForeignKey('sessions.id_session'))
    date = Column(DateTime, default=datetime.utcnow)
    type = Column(String, nullable=False)  # ex: visage_detecte, regard_hors_ecran
    message = Column(String, nullable=False)

    session = relationship('Session', back_populates='logs')

# --- Score ---
class Score(Base):
    __tablename__ = 'scores'
    id_score = Column(Integer, primary_key=True)
    id_session = Column(Integer, ForeignKey('sessions.id_session'), unique=True)
   # ✨ MÉTRIQUES DÉTAILLÉES
    score_final = Column(Float, default=0.0)  # Score final (0-100) calculé à la fin
    score_attention = Column(Float, default=1.0)  # Score attention en temps réel (0-1)
    
    total_frames_analyzed = Column(Integer, default=0)
    frames_concentre = Column(Integer, default=0)
    frames_distrait = Column(Integer, default=0)
    
    nb_fraudes_detectees = Column(Integer, default=0)
    nb_alertes_regard = Column(Integer, default=0)
    nb_alertes_yeux_fermes = Column(Integer, default=0)
    nb_alertes_multiple_faces = Column(Integer, default=0)
    nb_alertes_absence = Column(Integer, default=0)

    session = relationship('Session', back_populates='score')
