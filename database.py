import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import create_engine, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column
from sqlalchemy import ForeignKey

load_dotenv()

engine = create_engine(os.getenv("DATABASE_URL"))     # the live connection
SessionLocal = sessionmaker(bind=engine)              # opens db sessions
Base = declarative_base()                             # parent for all tablsss , Like @Entity base behavior.

class ResearchSession(Base):
    __tablename__ = "research_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    topic: Mapped[str] = mapped_column(String(500))
    summary: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

class Source(Base):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    #this column points to a row in research_sessions.
    #  It's what links a source to its session. Same as a @ManyToOne join column.
    session_id: Mapped[int] = mapped_column(ForeignKey("research_sessions.id"))
    url: Mapped[str] = mapped_column(Text)
    title: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    
def create_tables():
    Base.metadata.create_all(engine)   #"create any of my tables that don't exist yet." Run once.

if __name__ == "__main__":
    create_tables()
    print("Tables created.")