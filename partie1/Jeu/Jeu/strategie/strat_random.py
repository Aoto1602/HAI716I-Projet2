<<<<<<<< HEAD:partie1/Jeu/Jeu/strategie/strat_random.py
from partie1.Jeu.Jeu.strategie.strategy import Strategy
========
from partie1.Jeu.strategie.strategy import Strategy
>>>>>>>> origin/aoto:partie1/Jeu/strategie/strat_random.py

# C ou D au hasard, une chance sur deux : sert de témoin
class RANDOM(Strategy):
    name = "RANDOM"

    def play(self, h1, h2, rng):
        return "C" if rng.random() < 0.5 else "D"