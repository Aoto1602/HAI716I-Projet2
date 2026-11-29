"""Le jeu du tee-shirt : paramètres, population, paires, tours, mesures."""

import random
import statistics
from dataclasses import asdict, dataclass

from Jeu.agent import Agent
from Jeu.regle import B, R


# ---------------------------------------------------------------------------
# Paramètres d'une expérience
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Config:
    """Une expérience = une Config. Les valeurs par défaut donnent le jeu de base."""

    n_agents: int = 100        # taille de la population
    memory: int = 10           # longueur de la mémoire
    max_rounds: int = 1000     # arrêt des parties qui ne convergent pas
    seed: int = 42             # graine de base : les parties utilisent 42-0, 42-1, ...
    n_seeds: int = 100         # nombre de parties par mesure

    # Étape 3 (désactivé par défaut)
    part_tetus: float = 0.0    # part des agents qui ne changent jamais de couleur
    anneau: bool = False       # True : chacun ne joue qu'avec ses deux voisins sur un anneau
    asymetrique: bool = False  # True : la moitié préfère le rouge, l'autre le bleu (gains 3 / 2)

    def __post_init__(self):
        if not self.anneau and self.n_agents % 2:
            raise ValueError("Avec des paires au hasard, n_agents doit être pair.")
        if not 0 <= self.part_tetus < 1:
            raise ValueError("part_tetus doit être entre 0 et 1 (exclu).")

    def protocole(self):
        """Texte pour le journal : seulement les paramètres différents du jeu de base."""
        defaut = asdict(Config())
        changes = [f"{k}={v}" for k, v in asdict(self).items() if v != defaut[k]]
        return "jeu de base" if not changes else "modifié : " + ", ".join(changes)


@dataclass
class Resultat:
    """Ce que renvoie une partie."""

    rounds: int            # tours joués
    converged: bool        # tous les agents non têtus de la même couleur ?
    winner: str | None     # couleur commune finale, ou None
    rouge_initial: float   # part de rouge au premier tour


# ---------------------------------------------------------------------------
# Population
# ---------------------------------------------------------------------------


"""
Explication de parametre
regle:les regle pour agent




rng:

import random
rng = random.Random(seed)
"""

def creer_population(rule, cfg, rng):
    """Crée les agents. Tous les tirages se font ici, avant la partie et dans
    le même ordre : deux règles lancées avec la même graine partent donc
    exactement de la même population."""
    n = cfg.n_agents
    colors = [rng.choice((R, B)) for _ in range(n)]

    ordre = list(range(n))
    rng.shuffle(ordre)
    tetus = set(ordre[:round(cfg.part_tetus * n)])        # têtus tirés au hasard

    prefs = [None] * n
    if cfg.asymetrique:
        moitie = ordre[:]
        rng.shuffle(moitie)
        for k, i in enumerate(moitie):
            prefs[i] = R if k < n // 2 else B              # moitié rouge, moitié bleu

    return [Agent(i, colors[i], rule, memory=cfg.memory,
                  stubborn=i in tetus, prefere=prefs[i])
            for i in range(n)]


# ---------------------------------------------------------------------------
# Formation des paires
# ---------------------------------------------------------------------------

def paires_aleatoires(agents, rng):
    """Jeu de base : on mélange tout le monde et on forme des paires."""
    order = agents[:]
    rng.shuffle(order)
    return list(zip(order[::2], order[1::2]))


def paires_anneau(agents, rng):
    """Étape 3, voisinage : les agents sont placés sur un anneau, chacun a deux
    voisins (gauche et droite). Dans un ordre aléatoire, chaque agent libre est
    apparié à un voisin libre tiré au hasard. Sans voisin libre, il ne joue pas."""
    n = len(agents)
    libres = set(range(n))
    order = list(range(n))
    rng.shuffle(order)
    paires = []
    for i in order:
        if i not in libres:
            continue
        voisins = [j for j in ((i - 1) % n, (i + 1) % n) if j in libres and j != i]
        if not voisins:
            continue
        j = rng.choice(voisins)
        libres -= {i, j}
        paires.append((agents[i], agents[j]))
    return pairesconfig	



# ---------------------------------------------------------------------------
# Une partie
# ---------------------------------------------------------------------------

def jouer_tour(agents, cfg, rng):
    """Un tour : former les paires, chacun observe son partenaire,
    puis tous ceux qui ont joué changent de couleur en même temps."""
    paires = paires_anneau(agents, rng) if cfg.anneau else paires_aleatoires(agents, rng)

    joueurs = []
    for a, b in paires:
        ca, cb = a.color, b.color          # couleurs lues avant toute observation
        a.observe(cb)
        b.observe(ca)
        joueurs += [a, b]

    # Un agent qui n'a pas joué n'a rien appris : il garde sa couleur.
    nouvelles = [a.decide(rng) for a in joueurs]   # 1. tous décident
    for a, c in zip(joueurs, nouvelles):           # 2. puis tous changent
        a.color = c


def couleur_commune(agents):
    """Couleur portée par tous les agents non têtus, ou None s'il y en a deux."""
    couleurs = {a.color for a in agents if not a.stubborn}
    return couleurs.pop() if len(couleurs) == 1 else None


def simulate(rule, cfg, rng):
    """Une partie, jusqu'à la convergence ou max_rounds."""
    agents = creer_population(rule, cfg, rng)
    rouge_initial = sum(a.color == R for a in agents) / len(agents)
    for t in range(1, cfg.max_rounds + 1):
        jouer_tour(agents, cfg, rng)
        winner = couleur_commune(agents)
        if winner:
            return Resultat(t, True, winner, rouge_initial)
    return Resultat(cfg.max_rounds, False, None, rouge_initial)


# ---------------------------------------------------------------------------
# Plusieurs parties et mesures
# ---------------------------------------------------------------------------

def run_many(rule, cfg):
    """Une partie par graine : 42-0, 42-1, ... Mêmes graines pour toutes les règles."""
    return [simulate(rule, cfg, random.Random(f"{cfg.seed}-{s}")) for s in range(cfg.n_seeds)]


def resume(resultats):
    """Mesures sur un ensemble de parties."""
    ok = [r for r in resultats if r.converged]
    tours = [r.rounds for r in ok]
    # La couleur qui gagne était-elle déjà majoritaire au départ ?
    majo = [r for r in ok if r.rouge_initial != 0.5]
    gagne_majo = sum((r.winner == R) == (r.rouge_initial > 0.5) for r in majo)
    return {
        "parties": len(resultats),
        "convergees": len(ok),
        "taux_convergence": len(ok) / len(resultats),
        "tours_median": statistics.median(tours) if tours else None,
        "tours_moyen": statistics.mean(tours) if tours else None,
        "tours_max": max(tours) if tours else None,
        "victoires_rouge": sum(r.winner == R for r in ok),
        "victoires_bleu": sum(r.winner == B for r in ok),
        "majorite_initiale_gagne": gagne_majo / len(majo) if majo else None,
    }