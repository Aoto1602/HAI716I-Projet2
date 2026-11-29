from regles.regle import REGLE


# Imitation : prendre la couleur du dernier partenaire.
# Origine : modèle du votant (voter model), Clifford et Sudbury (1973), Holley et Liggett (1975).
# N'utilise que la dernière observation : la mémoire plus ancienne est ignorée.
class IMITATION(REGLE):
    nom = "Imitation"

    def choisir(self, couleur, couleurs_vues, points, rng):
        if not couleurs_vues:          # rien observé : on garde sa couleur
            return couleur
        return couleurs_vues[-1]