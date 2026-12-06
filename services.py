import random

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import GameRun, Pokemon, RegionBoss, RunPokemon, User

MAX_TEAM_SIZE = 6
FINAL_STAGE = 12


def get_runs(session: Session) -> list[GameRun]:
    return session.query(GameRun).all()


def get_run(session: Session, run_id: int) -> GameRun:
    run = session.get(GameRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Забег не найден")
    return run


def create_run(session: Session, user_id: int) -> GameRun:
    if not session.get(User, user_id):
        raise HTTPException(status_code=404, detail="Игрок не найден")

    # БИЗНЕС-ПРАВИЛО: только один активный забег у игрока
    active = session.query(GameRun).filter_by(user_id=user_id, status="active").count()
    if active >= 1:
        raise HTTPException(status_code=400,
                            detail="У игрока уже есть активный забег — сначала доиграй его")

    run = GameRun(user_id=user_id)
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


def update_run(session: Session, run_id: int, current_stage: int,
               spins_count: int, status: str) -> GameRun:
    run = get_run(session, run_id)
    run.current_stage = current_stage
    run.spins_count = spins_count
    run.status = status
    session.commit()
    session.refresh(run)
    return run


def delete_run(session: Session, run_id: int) -> None:
    run = get_run(session, run_id)
    session.delete(run)
    session.commit()


def spin_wheel(session: Session, run_id: int) -> dict:
    run = get_run(session, run_id)
    if run.status != "active":
        raise HTTPException(status_code=400, detail="Забег завершён — крутить колесо нельзя")
    if len(run.team) >= MAX_TEAM_SIZE:
        raise HTTPException(status_code=400, detail="Команда уже полная (6 покемонов)")

    pokemons = session.query(Pokemon).all()
    if not pokemons:
        raise HTTPException(status_code=404, detail="В базе нет покемонов — запусти seed.py")
    pokemon = random.choice(pokemons)

    member = RunPokemon(run_id=run.id, pokemon_id=pokemon.id, slot_number=len(run.team) + 1)
    session.add(member)
    run.spins_count += 1
    session.commit()
    session.refresh(run)

    return {
        "run_id": run.id,
        "pokemon": pokemon.name,
        "types": [t for t in (pokemon.type1, pokemon.type2) if t],
        "base_power": pokemon.base_power,
        "slot_number": member.slot_number,
        "spins_count": run.spins_count,
        "team_power": sum(m.pokemon.base_power for m in run.team),
    }


def battle_boss(session: Session, run_id: int) -> dict:  # уровень 2
    run = get_run(session, run_id)
    if run.status != "active":
        raise HTTPException(status_code=400, detail="Забег уже завершён")
    if not run.team:
        raise HTTPException(status_code=400, detail="Команда пустая — сначала покрути колесо")

    boss = session.query(RegionBoss).filter_by(stage_order=run.current_stage).first()
    if not boss:
        raise HTTPException(status_code=404, detail=f"Для этапа {run.current_stage} нет босса")

    team_power = sum(m.pokemon.base_power for m in run.team)
    win = team_power >= boss.required_power
    if not win:
        run.status = "lost"
    elif run.current_stage == FINAL_STAGE:
        run.status = "won"
    else:
        run.current_stage += 1
    session.commit()

    return {"boss": boss.name, "required_power": boss.required_power,
            "team_power": team_power, "win": win,
            "current_stage": run.current_stage, "status": run.status}