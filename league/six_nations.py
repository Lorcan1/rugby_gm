from league.league import League


class SixNations(League):
    def __init__(self, name: str, teams: list, year: str, conn=None):
        
        self.base_fixtures_2025 = [
            # Round 1
            ("France", "Wales"),
            ("Scotland", "Italy"),
            ("Ireland", "England"),
            # Round 2
            ("England", "France"),
            ("Wales", "Scotland"),
            ("Italy", "Ireland"),
            # Round 3
            ("Ireland", "Wales"),
            ("France", "Italy"),
            ("Scotland", "England"),
            # Round 4
            ("Wales", "France"),
            ("England", "Italy"),
            ("Ireland", "Scotland"),
            # Round 5
            ("Italy", "Wales"),
            ("Scotland", "France"),
            ("England", "Ireland"),
        ]
        super().__init__(name, teams, conn)
        self.fixtures = self.generate_fixtures(year)
        

    def generate_fixtures(self, year :str, base_year=2025):
        print(type(year))
        if not isinstance(year, int):
            return
        if (year - base_year) % 2 == 0:
            return self.base_fixtures_2025
        else:
            return [(away, home) for home, away in self.base_fixtures_2025]
