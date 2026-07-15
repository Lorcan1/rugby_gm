from league.six_nations import SixNations
from league.urc import Urc
from sql import SQL


if __name__ == "__main__":
   
    # league = SixNations("test-name", ['Ireland', 'France', 'England', 'Scotland', 'Italy', 'Wales'], 2026, conn)
    # league.process_league()
    sql = SQL()
    sql.create_tables()
    urc = Urc("Urc", ["Leinster", "Munster", "Ulster", "Connacht"])
    urc.process_league()