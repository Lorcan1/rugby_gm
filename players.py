from player import Player
from squads.six_nations_squads import six_nations_squads
from squads.irish_urc_squads import irish_urc_squads


class Players:
    def __init__(self, league_name: str ,team_name: str):
        self.league_name = league_name
        self.team_name = team_name
        if self.league_name.lower() == "six nations":
            self.squads = six_nations_squads
        elif self.league_name.lower() == "urc":
            self.squads = irish_urc_squads
        else:
            raise ValueError("Need a valid league name for squads: either Urc or Six Nations")
        self.players = self.get_team()


    def get_team(self):
        squad = []
        for player in self.squads[self.team_name]:
            player = Player(
                player["name"],
                player["position"],
                player["attacking"],
                player["defending"],
            )
            squad.append(player)
        return squad
