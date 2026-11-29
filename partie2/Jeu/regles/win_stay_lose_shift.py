from regles.regle import REGLE


# Win-Stay Lose-Shift : garder sa couleur si on a gagné au dernier tour, en changer sinon.
# Origine : PAVLOV de la partie 1, Kraines et Kraines (1989), Nowak et Sigmund (1993).
# N'utilise que le résultat du dernier tour, pas la couleur vue.
class WIN_STAY_LOSE_SHIFT(REGLE):
    nom = "Win_stay_lose_shift"

    def choisir(self, couleur, couleurs_vues, points, rng):
        if not points:                 # rien observé : on garde sa couleur
            return couleur
        if points[-1] > 0:             # gagné (1, ou 3 / 2 avec les gains asymétriques)
            return couleur
        return "B" if couleur == "R" else "R"