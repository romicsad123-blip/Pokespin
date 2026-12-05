"""Pokespin API: CRUD для забегов (game_runs). Запуск: uvicorn main:app --reload"""
from datetime import datetime
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from database import get_session
from models import GameRun, User

app = FastAPI(title="Pokespin API", version="1.0")


# ───────────── Pydantic-схемы ─────────────
class GameRunCreate(BaseModel):
    """Что принимаем при создании забега: только чей он.
    id, этап, вращения, статус и дату база ставит сама."""
    user_id: int


class GameRunUpdate(BaseModel):
    """Что можно изменить в забеге. Pydantic не пропустит неправильные значения (ошибка 422)."""
    current_stage: int = Field(ge=1, le=12)  # 8 лидеров стадионов + 4 элитной четвёрки
    spins_count: int = Field(ge=0)
    status: Literal["active", "won", "lost"]


class GameRunRead(BaseModel):
    """Что отдаём клиенту."""
    model_config = ConfigDict(from_attributes=True)  # то же, что class Config в уроке

    id: int
    user_id: int
    current_stage: int
    spins_count: int
    status: str
    started_at: datetime


def get_run_or_404(run_id: int, session: Session) -> GameRun:
    run = session.get(GameRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Забег не найден")
    return run


# ───────────── CRUD ─────────────
@app.get("/runs", response_model=list[GameRunRead])
def get_runs(session: Session = Depends(get_session)):
    return session.query(GameRun).all()


@app.get("/runs/{run_id}", response_model=GameRunRead)
def get_run(run_id: int, session: Session = Depends(get_session)):
    return get_run_or_404(run_id, session)


@app.post("/runs", response_model=GameRunRead, status_code=201)
def create_run(data: GameRunCreate, session: Session = Depends(get_session)):
    # SQLite сам не проверяет ForeignKey, поэтому проверяем игрока вручную
    if not session.get(User, data.user_id):
        raise HTTPException(status_code=404, detail="Игрок не найден")
    run = GameRun(user_id=data.user_id)
    session.add(run)
    session.commit()
    session.refresh(run)  # подтянули присвоенный id и значения по умолчанию
    return run


@app.put("/runs/{run_id}", response_model=GameRunRead)
def update_run(run_id: int, data: GameRunUpdate, session: Session = Depends(get_session)):
    run = get_run_or_404(run_id, session)
    run.current_stage = data.current_stage
    run.spins_count = data.spins_count
    run.status = data.status
    session.commit()
    session.refresh(run)
    return run


@app.delete("/runs/{run_id}")
def delete_run(run_id: int, session: Session = Depends(get_session)):
    run = get_run_or_404(run_id, session)
    session.delete(run)  # покемоны команды удалятся вместе с забегом (cascade в models.py)
    session.commit()
    return {"detail": "Забег удалён"}
