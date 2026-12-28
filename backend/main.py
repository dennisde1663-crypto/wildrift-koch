import os
from contextlib import asynccontextmanager
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, Depends
from sqlmodel import Field, Session, SQLModel, create_engine, select

# Database setup
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://coach:coach_dev@localhost:5432/wildrift",
)
engine = create_engine(DATABASE_URL)

# Champion model
class Champion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    roles: str  # Comma-separated internally
    damage_type: str
    difficulty: int
    patch_version: str
    source_url: str
    verified_at: datetime = Field(default_factory=datetime.utcnow)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def seed_initial_data():
    with Session(engine) as session:
        statement = select(Champion).limit(1)
        results = session.exec(statement).all()
        if not results:
            champions = [
                Champion(
                    name="Ahri",
                    roles="Mage,Assassin",
                    damage_type="Magic",
                    difficulty=3,
                    patch_version="5.0",
                    source_url="https://wildrift.leagueoflegends.com",
                ),
                Champion(
                    name="Yasuo",
                    roles="Fighter,Assassin",
                    damage_type="Physical",
                    difficulty=3,
                    patch_version="5.0",
                    source_url="https://wildrift.leagueoflegends.com",
                ),
            ]
            session.add_all(champions)
            session.commit()

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    seed_initial_data()
    yield

app = FastAPI(title="Wild Rift AI Pro Coach API", lifespan=lifespan)

from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    with Session(engine) as session:
        yield session

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/champions")
def list_champions(q: str = "", db: Session = Depends(get_db)):
    statement = select(Champion).order_by(Champion.name)
    if q.strip():
        statement = statement.where(Champion.name.ilike(f"%{q.strip()}%"))
    champions = db.exec(statement).all()
    return [
        {
            "id": champion.id,
            "name": champion.name,
            "roles": champion.roles.split(","),
            "damage_type": champion.damage_type,
            "difficulty": champion.difficulty,
            "patch_version": champion.patch_version,
            "source_url": champion.source_url,
            "verified_at": champion.verified_at.isoformat(),
        }
        for champion in champions
    ]