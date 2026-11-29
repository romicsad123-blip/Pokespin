"""Модели базы данных по ER-диаграмме (SQLAlchemy 2.0)."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

DATABASE_URL = "sqlite:///project.db"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # один пользователь -> много забегов
    runs: Mapped[list["GameRun"]] = relationship(back_populates="user")


class GameRun(Base):
    __tablename__ = "game_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    current_stage: Mapped[int] = mapped_column(Integer, default=1)
    spins_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="active")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    user: Mapped["User"] = relationship(back_populates="runs")
    # один забег -> много покемонов в команде
    team: Mapped[list["RunPokemon"]] = relationship(back_populates="run")


class Pokemon(Base):
    __tablename__ = "pokemons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    type1: Mapped[str] = mapped_column(String(20), nullable=False)
    type2: Mapped[str | None] = mapped_column(String(20), nullable=True)
    base_power: Mapped[int] = mapped_column(Integer, nullable=False)
    # связь таблицы сама с собой: в кого эволюционирует.
    # nullable=True, потому что у последней формы эволюции нет.
    evolves_to_id: Mapped[int | None] = mapped_column(ForeignKey("pokemons.id"), nullable=True)
    sprite_url: Mapped[str | None] = mapped_column(String(255), nullable=True)

    evolves_to: Mapped["Pokemon | None"] = relationship(remote_side=[id])


class RunPokemon(Base):
    __tablename__ = "run_pokemons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("game_runs.id"), nullable=False)
    pokemon_id: Mapped[int] = mapped_column(ForeignKey("pokemons.id"), nullable=False)
    slot_number: Mapped[int] = mapped_column(Integer, nullable=False)
    is_evolved: Mapped[bool] = mapped_column(Boolean, default=False)

    run: Mapped["GameRun"] = relationship(back_populates="team")
    pokemon: Mapped["Pokemon"] = relationship()


class RegionBoss(Base):
    __tablename__ = "region_bosses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stage_order: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    role: Mapped[str] = mapped_column(String(30), nullable=False)
    badge_or_title: Mapped[str] = mapped_column(String(50), nullable=False)
    required_power: Mapped[int] = mapped_column(Integer, nullable=False)
