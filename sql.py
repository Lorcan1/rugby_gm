import sqlite3

# ---- Database ----

def get_connection():
    conn = sqlite3.connect("six_nations.db")
    return conn

def create_tables(conn):
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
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
            score_type TEXT
            FOREIGN KEY (result_id) REFERENCES results(id)
        )
    """)

    conn.commit()

def save_result(conn, round, home_team, away_team, home_tries, away_tries):
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO results (round, home_team, away_team, home_tries, away_tries)
        VALUES (?, ?, ?, ?, ?)
    """, (round, home_team, away_team, home_tries, away_tries))
    conn.commit()
    return cursor.lastrowid  # return the result_id for linking try scorers

def save_try_scorer(conn, result_id, player_name, team):
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO try_scorers (result_id, player_name, team)
        VALUES (?, ?, ?)
    """, (result_id, player_name, team))
    conn.commit()

def get_standings(conn):
    cursor = conn.cursor()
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

def get_top_scorers(conn, limit=10):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT player_name, team, COUNT(*) AS tries
        FROM try_scorers
        GROUP BY player_name, team
        ORDER BY tries DESC
        LIMIT ?
    """, (limit,))
    return cursor.fetchall()