import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import create_engine, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column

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

def create_tables():
    Base.metadata.create_all(engine)   #"create any of my tables that don't exist yet." Run once.

if __name__ == "__main__":
    create_tables()
    print("Tables created.")