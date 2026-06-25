from sql import get_connection, create_tables
from league.six_nations import SixNations
from league.urc import Urc


if __name__ == "__main__":
    # conn = get_connection()
    # create_tables(conn)
    # league = SixNations("test-name", ['Ireland', 'France', 'England', 'Scotland', 'Italy', 'Wales'], 2026, conn)
    # league.process_league()

    urc = Urc("Urc", ["Leinster", "Munster", "Ulster", "Connacht"])
    urc.process_league()