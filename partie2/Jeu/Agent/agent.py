from collections import deque
 
 
class AGENT:
 
    tetu = False    # l'agent ne change pas de couleur, même s'il perd
    prefere = None  # couleur préférée (R ou B) pour l'asymétrique
    couleur_gagnante = None # communication sur succès : couleur qui a fait gagner l'agent au tour précédent (None si pas joué ou perdu)
 
    def __init__(self, id, regle, couleur, taille_memoire):
        self.id = id
        self.regle = regle
        self.couleur = couleur
        self.taille_memoire = taille_memoire
        self.couleurs_vues = deque(maxlen=taille_memoire)
        self.points = deque(maxlen=taille_memoire)
 
    # gain : calculé par le jeu (teeshirt.gain), qui tient compte des gains asymétriques
    def observer(self, couleur_partenaire, gain):
        self.couleurs_vues.append(couleur_partenaire)
        self.points.append(gain)
 
    def recevoir_couleur(self, couleur_vue):
        self.couleurs_vues.append(couleur_vue)
        self.points.append(None)

    def oublier(self):
        self.couleurs_vues.clear()
        self.points.clear()
 
    def choisir_couleur(self, rng):
        # tuple pour éviter la modification de la mémoire par la règle
        self.couleur = self.regle.choisir(self.couleur, tuple(self.couleurs_vues), tuple(self.points), rng)