from partie2.Jeu.regles.regle import REGLE

class PLUS_FORTE_RECOMPENSE_CUMULEE(REGLE):
    nom = "Plus forte récompense cumulée"

    def choisir(self, couleur, couleurs_vues, points, rng):
        bilan = {"R": 0, "B": 0}
        for couleur_partenaire, point in zip(couleurs_vues, points):
            if point == None:
                continue
            if point == 1:
                couleur_portee = couleur_partenaire
                bilan[couleur_portee] += 1
            else:
                couleur_portee = "B" if couleur_partenaire == "R" else "R"
                bilan[couleur_portee] -= 1
        autre_couleur = "B" if couleur == "R" else "R"
        if bilan[autre_couleur] > bilan[couleur]:
            return autre_couleur
        return couleur