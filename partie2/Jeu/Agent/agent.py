from collections import deque


class AGENT:
    def __init__(self, id, regle, couleur, taille_memoire):
        self.id = id
        self.regle = regle
        self.couleur = couleur
        self.taille_memoire = taille_memoire
        self.couleurs_vues = deque(maxlen=taille_memoire)
        self.points = deque(maxlen=taille_memoire)

    def observer(self, couleur_partenaire):
        self.couleurs_vues.append(couleur_partenaire)
        self.points.append(1 if couleur_partenaire == self.couleur else 0)

    def recevoir_couleur(self, couleur_vue):
        self.couleurs_vues.append(couleur_vue)

    def choisir_couleur(self, rng):
        # tuple pour éviter la modification de la mémoire par la règle
        self.couelur = self.regle.choisir(self.couleur, tuple(self.couleurs_vues), tuple(self.points), rng)