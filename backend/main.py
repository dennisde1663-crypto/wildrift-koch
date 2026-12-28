Şimdi bu backend kodlarını oraya yapıştırabilirsin. Veritabanı bağlantısı, şampiyon modeli ve arama ucu hepsi hazır.```python
import os
from datetime import datetime
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import (
create_engine, String, Integer, DateTime, Text, select
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
DATABASE_URL = os.getenv(
"DATABASE_URL",
"postgresql+psycopg://coach:coach_dev@localhost:5432/wildrift",
)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
class Base(DeclarativeBase):
pass
class Champion(Base):
tablename = "champions"
id: Mapped[int] = mapped_column(Integer, primary_key=True)
name: Mapped[str] = mapped_column(String(80), unique=True, index=True)
roles: Mapped[str] = mapped_column(String(160))
damage_type: Mapped[str] = mapped_column(String(20))
difficulty: Mapped[int] = mapped_column(Integer)
playstyle: Mapped[str] = mapped_column(Text, default="")
strengths: Mapped[str] = mapped_column(Text, default="")
weaknesses: Mapped[str] = mapped_column(Text, default="")
patch_version: Mapped[str] = mapped_column(String(30))
source_url: Mapped[str] = mapped_column(Text)
verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
Base.metadata.create_all(engine)
app = FastAPI(title="Wild Rift AI Pro Coach API")
app.add_middleware(
CORSMiddleware,
allow_origins=["http://localhost:3000"],
allow_methods=[""],
allow_headers=[""],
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
champions = db.scalars(statement).all()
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

