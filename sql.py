import sqlite3


class SQL:
    def __init__(self):
        self.conn = sqlite3.connect("six_nations.db")


    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                saved BOOLEAN DEFAULT 0,
                competition TEXT,
                round INTEGER,
                home_team TEXT,
                away_team TEXT,
                home_score INTEGER,
                away_score INTEGER
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scorers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                result_id INTEGER,
                player_name TEXT,
                team TEXT,
                score_type TEXT,
                FOREIGN KEY (result_id) REFERENCES results(id)
            )
        """)

        cursor.execute("""
            DELETE FROM scorers WHERE result_id IN (
                SELECT id FROM results WHERE saved = 0
            )
        """)

        cursor.execute("""
            DELETE FROM results WHERE saved = 0
        """)

        self.conn.commit()


    def save_result(self, competition, round, home_team, away_team, home_score, away_score):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO results (competition, round, home_team, away_team, home_score, away_score)
            VALUES (?,?, ?, ?, ?, ?)
        """,
            (competition, round, home_team, away_team, home_score, away_score),
        )
        self.conn.commit()
        return cursor.lastrowid  # return the result_id for linking try scorers


    def save_scorer(self, result_id, player_name, team, score_type):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO scorers (result_id, player_name, team, score_type)
            VALUES (?, ?, ?, ?, ?)
        """,
            (result_id, player_name, team),
        )
        self.conn.commit()

    def save_scorers(self, result_id, scorers):
        cursor = self.conn.cursor()
        cursor.executemany("""
            INSERT INTO scorers (result_id, player_name, team, score_type)
            VALUES (?, ?, ?, ?)
        """, [(result_id, *s) for s in scorers])
        self.conn.commit()


    def get_standings(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT
                team,
                COUNT(*) AS P,
                SUM(win) AS W,
                SUM(draw) AS D,
                SUM(loss) AS L,
                SUM(pd) AS PD,
                SUM(pts) AS Pts
            FROM (
                SELECT
                    home_team AS team,
                    CASE WHEN home_tries > away_tries THEN 1 ELSE 0 END AS win,
                    CASE WHEN home_tries = away_tries THEN 1 ELSE 0 END AS draw,
                    CASE WHEN home_tries < away_tries THEN 1 ELSE 0 END AS loss,
                    (home_tries - away_tries) AS pd,
                    CASE
                        WHEN home_tries > away_tries THEN 3
                        WHEN home_tries = away_tries THEN 1
                        ELSE 0
                    END AS pts
                FROM results
                UNION ALL
                SELECT
                    away_team AS team,
                    CASE WHEN away_tries > home_tries THEN 1 ELSE 0 END AS win,
                    CASE WHEN away_tries = home_tries THEN 1 ELSE 0 END AS draw,
                    CASE WHEN away_tries < home_tries THEN 1 ELSE 0 END AS loss,
                    (away_tries - home_tries) AS pd,
                    CASE
                        WHEN away_tries > home_tries THEN 3
                        WHEN away_tries = home_tries THEN 1
                        ELSE 0
                    END AS pts
                FROM results
            )
            GROUP BY team
            ORDER BY Pts DESC, PD DESC
        """)
        return cursor.fetchall()


    def get_top_scorers(self,limit=10):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT player_name, team, COUNT(*) AS tries
            FROM try_scorers
            GROUP BY player_name, team
            ORDER BY tries DESC
            LIMIT ?
        """,
            (limit,),
        )
        return cursor.fetchall()
