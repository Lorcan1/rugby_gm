from players import Players
from match_engine import MatchEngine
from sql import SQL

class League():
    def __init__(self, name, teams):
        self.name = name
        self.sql = SQL()
        self.teams = self.create_teams(teams)
        self.table = {team: {"Played": 0, "Won": 0, "Drawn": 0, "Lost": 0, "Pd": 0, "Pts": 0} for team in self.teams.keys()}
        self.fixtures = self.generate_fixtures(teams)

    def create_teams(self, team_names):
        teams = {}
        for team in team_names:
            teams[team] = Players(self.name, team)
        return teams
    
    def generate_fixtures(self, teams: list[str]) -> list[tuple[str, str]]:
        fixtures = []
        for i, home in enumerate(teams):
            for j, away in enumerate(teams):
                if i != j:
                    fixtures.append((home, away))
        return fixtures
       

    def process_league(self):
        fixture_counter = 0
        for fixture in self.fixtures:
            home_players =  self.teams[fixture[0]]
            away_players = self.teams[fixture[1]]
            round_num = int((fixture_counter/3) + 1)
            match_engine = MatchEngine(home_players, away_players, round_num, self.name)
            home_score, away_score = match_engine.process_match()
            # print(home_players.team_name, away_players.team_name, home_score, away_score)
            
            self.process_table(home_players.team_name, away_players.team_name, home_score, away_score, round_num)
            fixture_counter += 1 
        self.print_table()
        for team, squad in self.teams.items():
            for player in squad.players:
                print(f"Team : {team}, Player: {player.name}, Scored: {player.points_scored}")
  
    def process_table(self, home, away, home_score, away_score, round_num):
        self.table[home]["Played"] += 1 
        self.table[away]["Played"] += 1 
        self.table[home]["Pd"] += (home_score - away_score)
        self.table[away]["Pd"] += (away_score - home_score)


        if home_score > away_score:
            self.table[home]["Won"] += 1
            self.table[home]["Pts"] += 3 
            self.table[away]["Lost"] += 1
        elif home_score < away_score:
            self.table[away]["Won"] += 1
            self.table[away]["Pts"] += 3 
            self.table[home]["Lost"] += 1
        elif home_score == away_score:
            self.table[home]["Drawn"] += 1
            self.table[away]["Drawn"] += 1
            self.table[home]["Pts"] += 1 
            self.table[away]["Pts"] += 1

        # result_id = self.sql.save_result(self.name, round_num, home, away, home_score, away_score)
        # print(f"Result id: {result_id}")

        

    def print_table(self):
        sorted_table = sorted(self.table.items(), key=lambda x: (x[1]['Pts'], x[1]['Pd']), reverse=True)

        col_widths = {'team': 10, 'P': 4, 'W': 4, 'D': 4, 'L': 4, 'PD': 6, 'Pts': 5}

        def row(pos, team, stats):
            pd = f"+{stats['Pd']}" if stats['Pd'] > 0 else str(stats['Pd'])
            return f"  {pos:<3} {'  ' + team:<{col_widths['team']}}  {stats['Played']:^{col_widths['P']}} {stats['Won']:^{col_widths['W']}} {stats['Drawn']:^{col_widths['D']}} {stats['Lost']:^{col_widths['L']}} {pd:^{col_widths['PD']}}  {stats['Pts']:^{col_widths['Pts']}}"

        header = f"  {'':3} {'  Team':<{col_widths['team']}}  {'P':^{col_widths['P']}} {'W':^{col_widths['W']}} {'D':^{col_widths['D']}} {'L':^{col_widths['L']}} {'PD':^{col_widths['PD']}}  {'Pts':^{col_widths['Pts']}}"
        divider = "  " + "-" * (len(header) - 2)

        print()
        print(f"  🏉  {self.name} - Final Standings")
        print(divider)
        print(header)
        print(divider)
        for i, (team, stats) in enumerate(sorted_table, 1):
            print(row(i, team, stats))
        print(divider)
        print()