import random
from constants import POSITION_TRY_WEIGHTS
from sql import SQL


class MatchEngine:
    def __init__(self, home_team, away_team, round_num, competition):
        self.home_team = home_team
        self.away_team = away_team
        self.round_num = round_num
        self.competition = competition
        self.points = {"try": 5, "conversion": 2, "penalty": 3}
        self.sql = SQL()
        self.scoreres = []

    def process_match(self):
        home_total_attacking_score, away_total_attacking_score = 0, 0
        home_total_defending_score, away_total_defending_score = 0, 0
        for home_player in self.home_team.players:
            home_total_attacking_score += home_player.attacking
            home_total_defending_score += home_player.defending
        for away_player in self.away_team.players:
            away_total_attacking_score += away_player.attacking
            away_total_defending_score += away_player.defending

        home_advantage = 1.1

        home_total_attacking_score *= home_advantage
        home_total_defending_score *= home_advantage

        home_score = home_total_attacking_score / (
            home_total_attacking_score + away_total_defending_score
        )
        away_score = away_total_attacking_score / (
            away_total_attacking_score + home_total_defending_score
        )

        home_points = self.generate_score(home_score, self.home_team)
        away_points = self.generate_score(away_score, self.away_team)

        result_id = self.sql.save_result(self.competition, self.round_num, self.home_team.team_name, self.away_team.team_name, home_points, away_points)
        self.sql.save_scorers(result_id, self.scoreres)


        return (home_points, away_points)

    def generate_score(self, attack_prob, team, num_attempts=10):
        score = 0
        for _ in range(num_attempts):
            if random.random() < attack_prob:
                score_type = random.choices(["try", "penalty"], weights=[0.6, 0.4])[0]
                if score_type == "try":
                    score += 5
                    self.pick_try_scorer(score_type, team)
                    if random.random() < 0.7:
                        score += 2
                        score_type = "conversion"
                        self.pick_try_scorer(score_type, team)

                else:
                    score += 3
                    self.pick_try_scorer(score_type, team)
        return score

    def pick_try_scorer(self, score_type, team):
        if score_type == "try":
            weights = []
            for player in team.players:
                position_weight = POSITION_TRY_WEIGHTS.get(player.position, 1.0)
                # Multiply position weight by attacking stat to blend both factors
                combined = position_weight * player.attacking
                weights.append(combined)

            scorer = random.choices(team.players, weights=weights, k=1)[0]
            scorer.points_scored += 5
            print(scorer.name + " scored a try!")
            self.scoreres.append((scorer.name, team.team_name, score_type))

        if score_type == "conversion" or score_type == "penalty":
            for player in team.players:
                if player.position == "Fly-half":
                    print(f"{player.name} kicked a {score_type}")
                    if score_type == "conversion":
                        player.points_scored += 2
                    elif score_type == "penalty":
                        player.points_scored += 3
                    self.scoreres.append((player.name, team.team_name, score_type))
                    break

