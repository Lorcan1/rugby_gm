import random
from squads import squads
from constants import POSITION_TRY_WEIGHTS
from sql import get_connection, create_tables, save_result
from Player import Player

class MatchEngine():
    def __init__(self, home_team, away_team):
        self.home_team = home_team
        self.away_team = away_team
        self.points = {'try': 5, 'conversion': 2, 'penalty':3}


    def process_match(self):
        home_total_attacking_score, away_total_attacking_score = 0,0
        home_total_defending_score, away_total_defending_score = 0,0
        for home_player in self.home_team.players:
            home_total_attacking_score += home_player.attacking
            home_total_defending_score += home_player.defending
        for away_player in self.away_team.players:
            away_total_attacking_score += away_player.attacking
            away_total_defending_score += away_player.defending
        
        home_advantage = 1.1

        home_total_attacking_score *= home_advantage
        home_total_defending_score *= home_advantage

        home_score = home_total_attacking_score / (home_total_attacking_score + away_total_defending_score)
        away_score = away_total_attacking_score / (away_total_attacking_score + home_total_defending_score)

        home_points = self.generate_score(home_score, self.home_team)
        away_points = self.generate_score(away_score, self.away_team)

        return (home_points, away_points)

    def generate_score(self, attack_prob, team, num_attempts=10):
        score = 0
        for _ in range(num_attempts):
            if random.random() < attack_prob:
                score_type = random.choices(
                    ['try', 'penalty'],
                    weights=[0.6, 0.4]
                )[0]
                if score_type == 'try':
                    score += 5
                    self.pick_try_scorer(score_type, team)
                    if random.random() < 0.7:
                        score += 2
                        score_type = 'conversion'
                        self.pick_try_scorer(score_type, team)
                        
                else:
                    score += 3
                    self.pick_try_scorer(score_type, team)
        return score
    
    def pick_try_scorer(self, score_type, team):
        if score_type == 'try':
            weights = []
            for player in team.players:
                position_weight = POSITION_TRY_WEIGHTS.get(player.position, 1.0)
                # Multiply position weight by attacking stat to blend both factors
                combined = position_weight * player.attacking
                weights.append(combined)
            
            scorer = random.choices(team.players, weights=weights, k=1)[0]
            scorer.points_scored += 5 
            print(scorer.name + " scored a try!")
            
            
        
        if score_type == 'conversion' or score_type == 'penalty':
            for player in team.players:
                if player.position == "Fly-half":
                    print(f"{player.name} kicked a {score_type}")
                    if score_type == 'conversion':
                        player.points_scored += 2
                    if score_type == 'penalty':
                        player.points_scored += 3
                    break
        

class Players():
    def __init__(self, team_name):
        self.team_name = team_name
        self.players = self.get_team()

    def get_team(self):
        squad = []
        for player in squads[self.team_name]:
            player = Player(player['name'], player['position'], player['attacking'], player['defending'])
            squad.append(player)
        return squad
        
class League():
    def __init__(self, year, conn):
        self.conn = conn
        self.base_fixtures_2025 = [
            # Round 1
            ('France',   'Wales'),
            ('Scotland', 'Italy'),
            ('Ireland',  'England'),
            # Round 2
            ('England',  'France'),
            ('Wales',    'Scotland'),
            ('Italy',    'Ireland'),
            # Round 3
            ('Ireland',  'Wales'),
            ('France',   'Italy'),
            ('Scotland', 'England'),
            # Round 4
            ('Wales',    'France'),
            ('England',  'Italy'),
            ('Ireland',  'Scotland'),
            # Round 5
            ('Italy',    'Wales'),
            ('Scotland', 'France'),
            ('England',  'Ireland'),
        ]
        self.fixtures = self.get_fixtures(year)
        self.teams = self.create_teams()
        self.table = {team: {"Played": 0, "Won": 0, "Drawn": 0, "Lost": 0, "Pd": 0, "Pts": 0} for team in self.teams.keys()}

    def create_teams(self):
        teams = {}
        for team in ['Ireland', 'France', 'England', 'Scotland', 'Italy', 'Wales']:
            teams[team] = Players(team)
        return teams
       
    def get_fixtures(self, year, base_year=2025):
        if (year - base_year) % 2 == 0:
            return self.base_fixtures_2025
        else:
            return [(away, home) for home, away in self.base_fixtures_2025]
        
    def process_league(self):
        fixture_counter = 0
        for fixture in self.fixtures:
            home_players =  self.teams[fixture[0]]
            away_players = self.teams[fixture[1]]
            match_engine = MatchEngine(home_players, away_players)
            home_score, away_score = match_engine.process_match()
            # print(home_players.team_name, away_players.team_name, home_score, away_score)
            round_num = int((fixture_counter/3) + 1)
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

        result_id = save_result(conn, round_num, home, away, home_score, away_score)

        

    def print_table(self):
        sorted_table = sorted(self.table.items(), key=lambda x: (x[1]['Pts'], x[1]['Pd']), reverse=True)

        col_widths = {'team': 10, 'P': 4, 'W': 4, 'D': 4, 'L': 4, 'PD': 6, 'Pts': 5}

        def row(pos, team, stats):
            pd = f"+{stats['Pd']}" if stats['Pd'] > 0 else str(stats['Pd'])
            return f"  {pos:<3} {'  ' + team:<{col_widths['team']}}  {stats['Played']:^{col_widths['P']}} {stats['Won']:^{col_widths['W']}} {stats['Drawn']:^{col_widths['D']}} {stats['Lost']:^{col_widths['L']}} {pd:^{col_widths['PD']}}  {stats['Pts']:^{col_widths['Pts']}}"

        header = f"  {'':3} {'  Team':<{col_widths['team']}}  {'P':^{col_widths['P']}} {'W':^{col_widths['W']}} {'D':^{col_widths['D']}} {'L':^{col_widths['L']}} {'PD':^{col_widths['PD']}}  {'Pts':^{col_widths['Pts']}}"
        divider = "  " + "-" * (len(header) - 2)

        print()
        print("  🏉  Six Nations - Final Standings")
        print(divider)
        print(header)
        print(divider)
        for i, (team, stats) in enumerate(sorted_table, 1):
            print(row(i, team, stats))
        print(divider)
        print()
         

if __name__ == '__main__': 
    conn = get_connection()
    create_tables(conn)
    league = League(2026, conn)
    league.process_league()