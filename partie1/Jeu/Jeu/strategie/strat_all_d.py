<<<<<<<< HEAD:partie1/Jeu/Jeu/strategie/strat_all_d.py
from partie1.Jeu.Jeu.strategie.strategy import Strategy
========
from partie1.Jeu.strategie.strategy import Strategy
>>>>>>>> origin/aoto:partie1/Jeu/strategie/strat_all_d.py

# toujours D : la stratégie « rationnelle » de la récurrence à rebours
class ALL_D(Strategy):
    name = "ALL-D"

    def play(self, h1, h2, rng):
        return "D"