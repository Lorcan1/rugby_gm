class Player():

    def __init__(self, name:str, position:str, attacking:int, defending:int):
        self.name:str = name
        self.position: str = position
        self.attacking: int = attacking
        self.defending : int = defending
        self.points_scored: int  = 0
