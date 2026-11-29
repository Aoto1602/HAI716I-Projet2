from partie2.Jeu.regles.regle import REGLE


class MAJORITE_SIMPLE(REGLE):
    nom = "Majorité simple"

    def choisir(self, couleur, couleurs_vues, points, rng):
            nb_R = couleurs_vues.count("R")
            nb_B = couleurs_vues.count("B")
            if nb_R > nb_B:
                return "R"
            elif nb_B > nb_R:
                return "B"
            else:
                return couleur