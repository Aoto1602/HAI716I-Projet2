class REGLE:
    nom = " - "
    communique = False

    def reinitialiser(self):
        pass

    # couleur : couleur actuelle de l'agent
    # couleurs_vues : tuple des couleurs vues par l'agent
    # points : tuple des points obtenus par l'agent
    # rng : générateur de nombres aléatoires
    def choisir(self, couleur, couleurs_vues, points, rng):
        raise NotImplementedError("Cette méthode doit être implémentée par les sous-classes")