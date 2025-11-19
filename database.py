import os
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Define base class for ORM models
Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    upload_date = Column(DateTime, default=datetime.utcnow)
    # Relationship to extracted data
    extracted_pages = relationship("ExtractedData", back_populates="document", cascade="all, delete-orphan")

class ExtractedData(Base):
    __tablename__ = "extracted_data"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    page_number = Column(Integer, nullable=False)
    raw_text = Column(Text, nullable=False)
    structured_json = Column(JSON, nullable=False)
    document = relationship("Document", back_populates="extracted_pages")

# SQLite engine and session factory
DB_PATH = os.path.join(os.path.dirname(__file__), "pdf_data.db")
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Create database tables if they do not exist."""
    Base.metadata.create_all(bind=engine)
