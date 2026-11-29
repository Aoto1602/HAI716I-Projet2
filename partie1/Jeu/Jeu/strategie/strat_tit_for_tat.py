<<<<<<<< HEAD:partie1/Jeu/Jeu/strategie/strat_tit_for_tat.py
from partie1.Jeu.Jeu.strategie.strategy import Strategy
========
from partie1.Jeu.strategie.strategy import Strategy
>>>>>>>> origin/aoto:partie1/Jeu/strategie/strat_tit_for_tat.py

# C au premier tour, puis rejouer le coup de l'adversaire au tour précédent
class TIT_FOR_TAT(Strategy):
    name = "TIT-FOR-TAT"

    def play(self, h1, h2, rng):
        if not h2: # premier tour
            return "C"
        else:
            return h2[-1] # rejouer le coup de l'adversaire au tour précédent