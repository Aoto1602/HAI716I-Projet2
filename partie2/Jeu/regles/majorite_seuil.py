from regles.regle import REGLE


# Majorité à seuil (conformisme) : ne changer de couleur que si l'autre couleur
# représente plus que `seuil` des couleurs vues ; sinon garder la sienne.
# Origine : transmission conformiste, Boyd et Richerson (1985).
# Avec seuil = 1/2 on retrouve la majorité simple ; plus le seuil est haut, plus l'agent résiste au changement.
class MAJORITE_SEUIL(REGLE):
    nom = "Majorite_seuil"
    seuil = 2/3


    def choisir(self, couleur, couleurs_vues, points, rng):
        if not couleurs_vues:          # rien observé : on garde sa couleur
            return couleur
        autre = "B" if couleur == "R" else "R"
        part_autre = couleurs_vues.count(autre) / len(couleurs_vues)
        if part_autre > self.seuil:
            return autre
        return couleur