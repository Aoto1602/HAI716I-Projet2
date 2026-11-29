<<<<<<<< HEAD:partie1/Jeu/Jeu/strategie/strat_all_c.py
from partie1.Jeu.Jeu.strategie.strategy import Strategy
========
from partie1.Jeu.strategie.strategy import Strategy
>>>>>>>> origin/aoto:partie1/Jeu/strategie/strat_all_c.py

# toujours D : la stratégie « rationnelle » de la récurrence à rebours
class ALL_C(Strategy):
    name = "ALL-C"

    def play(self, h1, h2, rng):
        return "C"