from league.league import League


class Urc(League):
    def __init__(self, name: str, teams: list, conn=None):
        super().__init__(name, teams, conn)
