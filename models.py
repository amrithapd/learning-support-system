from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    classroom = Column(String)  # 'Class' is a keyword
    syllabus = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    sessions = relationship("GameSession", back_populates="student")

class GameSession(Base):
    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    game_type = Column(String)  # 'reaction_tap', 'reading', 'number_galaxy', etc.
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    
    # Store raw metrics as JSON for flexibility (e.g., {"reaction_times": [0.2, 0.3], "errors": 1})
    raw_metrics = Column(JSON, default={})
    
    student = relationship("Student", back_populates="sessions")
    analysis_result = relationship("AnalysisResult", back_populates="session", uselist=False)

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("game_sessions.id"))
    
    # AI Predictions
    risk_score_adhd = Column(Float, default=0.0)
    risk_score_dyslexia = Column(Float, default=0.0)
    risk_score_dyscalculia = Column(Float, default=0.0)
    
    flagged_issues = Column(JSON, default=[]) # List of strings e.g. ["High Reaction Variance"]
    recommendations = Column(JSON, default=[]) # List of recommended games
    
    session = relationship("GameSession", back_populates="analysis_result")
