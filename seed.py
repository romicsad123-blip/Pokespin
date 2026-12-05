import models
from datetime import datetime
from database import SessionLocal

def seed_database():
    models.Base.metadata.create_all(bind=models.engine)

    session = models.SessionLocal()

    session.query(models.RunPokemon).delete()
    session.query(models.GameRun).delete()
    session.query(models.User).delete()
    session.query(models.RegionBoss).delete()
    session.query(models.Pokemon).delete()
    session.commit()

    print("Baza ochishena. Dobavlyaem novye testovye dannye...")

    bulbasaur = models.Pokemon(id=1, name="Bulbasaur", type1="Grass", type2="Poison", base_power=45, sprite_url="bulbasaur.png")
    charmander = models.Pokemon(id=4, name="Charmander", type1="Fire", type2=None, base_power=39, sprite_url="charmander.png")
    squirtle = models.Pokemon(id=7, name="Squirtle", type1="Water", type2=None, base_power=44, sprite_url="squirtle.png")
    gastly = models.Pokemon(id=92, name="Gastly", type1="Ghost", type2="Poison", base_power=30, sprite_url="gastly.png")
    metagross = models.Pokemon(id=376, name="Metagross", type1="Steel", type2="Psychic", base_power=100, sprite_url="metagross.png")
    
    session.add_all([bulbasaur, charmander, squirtle, gastly, metagross])
    session.commit() 

    ivysaur = models.Pokemon(id=2, name="Ivysaur", type1="Grass", type2="Poison", base_power=60, evolves_to_id=1, sprite_url="ivysaur.png")
    venusaur = models.Pokemon(id=3, name="Venusaur", type1="Grass", type2="Poison", base_power=80, evolves_to_id=2, sprite_url="venusaur.png")
    charmeleon = models.Pokemon(id=5, name="Charmeleon", type1="Fire", type2=None, base_power=58, evolves_to_id=4, sprite_url="charmeleon.png")
    charizard = models.Pokemon(id=6, name="Charizard", type1="Fire", type2="Flying", base_power=84, evolves_to_id=5, sprite_url="charizard.png")
    haunter = models.Pokemon(id=93, name="Haunter", type1="Ghost", type2="Poison", base_power=50, evolves_to_id=92, sprite_url="haunter.png")
    
    session.add_all([ivysaur, venusaur, charmeleon, charizard, haunter])
    session.commit()

    user1 = models.User(username="AshKetchum", email="ash@pallet.poke", hashed_password="hashed_password_1")
    user2 = models.User(username="RedTrainer", email="red@mtsilver.poke", hashed_password="hashed_password_2")
    session.add_all([user1, user2])
    session.commit()

    run1 = models.GameRun(user_id=user1.id, current_stage=3, spins_count=12, status="active")
    run2 = models.GameRun(user_id=user2.id, current_stage=8, spins_count=35, status="victory")
    session.add_all([run1, run2])
    session.commit()

    team1 = models.RunPokemon(run_id=run1.id, pokemon_id=1, slot_number=1, is_evolved=False)
    team2 = models.RunPokemon(run_id=run1.id, pokemon_id=4, slot_number=2, is_evolved=False)
    team3 = models.RunPokemon(run_id=run2.id, pokemon_id=376, slot_number=1, is_evolved=True)
    session.add_all([team1, team2, team3])
    session.commit()

    boss1 = models.RegionBoss(stage_order=1, name="Brock", role="Gym Leader", badge_or_title="Boulder Badge", required_power=50)
    boss2 = models.RegionBoss(stage_order=2, name="Misty", role="Gym Leader", badge_or_title="Cascade Badge", required_power=70)
    boss3 = models.RegionBoss(stage_order=3, name="Lt. Surge", role="Gym Leader", badge_or_title="Thunder Badge", required_power=90)
    boss4 = models.RegionBoss(stage_order=12, name="Lance", role="Elite Four Champion", badge_or_title="Champion Title", required_power=250)
    session.add_all([boss1, boss2, boss3, boss4])
    session.commit()

    print("Uspeshno dobavleno bolee 10 zapisey (pokemony, polzovateli, zabegi, bossy)!")

if __name__ == "__main__":
    seed_database()