from dataclasses import asdict, dataclass, field
import random
import statistics

from Agent.agent import AGENT


R, B = "R", "B"          # rouge, bleu
COULEURS = (R, B)


@dataclass(frozen=True)
class Config:
    nb_agents: int = 100
    memoire: int = None          # nombre de tours retenus par agent (None = mémoire illimitée)
    max_tours: int = 1000      # on arrête une partie qui ne converge pas
    seed: int = 42             # graine de base : les parties utilisent "42-0", "42-1", ...
    n_graines: int = 100       # nombre de parties par mesure

    part_tetus: float = 0.0    # part des agents qui ne changent jamais de couleur
    anneau: bool = False       # True : chacun ne joue qu'avec un de ses deux voisins sur un anneau
    asymetrique: bool = False  # True : la moitié préfère le rouge, l'autre le bleu
    gain_prefere: int = 3      # gain asymétrique : même couleur, et c'est ma couleur préférée
    gain_autre: int = 2        # gain asymétrique : même couleur, mais pas ma préférée
    memoire_variable: tuple = None  # (min, max) : longeur de la mémoire aléatoire entre min et max pour chaque agent
    proba_oubli: float = 0.0  # probabilité d'oublier toute sa mémoire à chaque tour (remise à zéro)

    def __post_init__(self):
        if not 0 <= self.part_tetus < 1:
            raise ValueError("part_tetus doit être entre 0 et 1 (exclu)")
        if not 0 <= self.proba_oubli <= 1:
            raise ValueError("proba_oubli doit être entre 0 et 1")
        if self.memoire_variable is not None and not 1 <= self.memoire_variable[0] <= self.memoire_variable[1]:
            raise ValueError("memoire_variable doit être (min, max) avec 1 <= min <= max")

    # texte pour le journal : seulement les paramètres qui diffèrent du jeu de base
    def protocole(self):
        defaut = asdict(Config())
        changes = [f"{cle}={valeur}" for cle, valeur in asdict(self).items() if valeur != defaut[cle]]
        return "jeu de base" if not changes else "modifié : " + ", ".join(changes)


JEU_DE_BASE = Config()


@dataclass
class Resultat:
    tours: int                  # tours joués
    gagnante: str | None        # couleur commune des agents non têtus, ou None (pas de convergence)
    part_rouge_initiale: float  # part de rouges au départ
    historique: list = field(default_factory=list)   # nombre de rouges à chaque tour (tour 0 compris)

    @property
    def convergee(self):
        return self.gagnante is not None


# gain d'un agent : 0 si son partenaire porte une autre couleur ;
# sinon 1 dans le jeu de base, et avec les gains asymétriques 3 pour sa couleur préférée, 2 pour l'autre
def gain(ma_couleur, couleur_partenaire, cfg=JEU_DE_BASE, prefere=None):
    if ma_couleur != couleur_partenaire:
        return 0
    if not cfg.asymetrique:
        return 1
    return cfg.gain_prefere if ma_couleur == prefere else cfg.gain_autre


# crée la population : chaque agent porte une couleur au hasard au premier tour.
# Tous les tirages se font ici et dans le même ordre, donc deux règles lancées avec la même graine partent de la même population.
def creer_population(regle_classe, cfg, rng):
    n = cfg.nb_agents
    couleurs = [rng.choice(COULEURS) for _ in range(n)]

    ordre = list(range(n))
    rng.shuffle(ordre)
    tetus = set(ordre[:round(cfg.part_tetus * n)])          # têtus tirés au hasard

    preferences = [None] * n
    if cfg.asymetrique:
        melange = ordre[:]
        rng.shuffle(melange)
        for rang, i in enumerate(melange):
            preferences[i] = R if rang < n // 2 else B       # moitié rouge, moitié bleu

    memoires = [cfg.memoire] * n
    if cfg.memoire_variable is not None:
        mini, maxi = cfg.memoire_variable
        memoires = [rng.randint(mini, maxi) for _ in range(n)]

    agents = []
    for i in range(n):
        regle = regle_classe()
        regle.reinitialiser()
        agent = AGENT(i, regle, couleurs[i], memoires[i])
        agent.tetu = i in tetus
        agent.prefere = preferences[i]
        agents.append(agent)
    return agents


# jeu de base : paires au hasard ; si le nombre d'agents est impair, le dernier ne joue pas ce tour
def former_paires(agents, rng):
    melange = agents[:]
    rng.shuffle(melange)
    return [(melange[k], melange[k + 1]) for k in range(0, len(melange) - 1, 2)]


# voisinage : les agents sont sur un anneau, chacun a deux voisins (gauche et droite).
# Dans un ordre aléatoire, chaque agent libre est apparié à un voisin libre tiré au hasard ;
# sans voisin libre, il ne joue pas ce tour.
def paires_anneau(agents, rng):
    n = len(agents)
    libres = set(range(n))
    ordre = list(range(n))
    rng.shuffle(ordre)
    paires = []
    for i in ordre:
        if i not in libres:
            continue
        voisins_libres = [j for j in ((i - 1) % n, (i + 1) % n) if j in libres and j != i]
        if not voisins_libres:
            continue
        j = rng.choice(voisins_libres)
        libres -= {i, j}
        paires.append((agents[i], agents[j]))
    return paires


# un tour : on forme les paires, chacun voit la couleur de son partenaire et gagne ou non,
# puis tous ceux qui ont joué mettent à jour leur couleur en même temps.
# Communication sur succès : un agent qui a gagné au tour précédent annonce à son partenaire
# de ce tour la couleur qui l'a fait gagner ; le partenaire range ce message dans sa mémoire.
def jouer_tour(agents, rng, cfg=JEU_DE_BASE):
    paires = paires_anneau(agents, rng) if cfg.anneau else former_paires(agents, rng)
    joueurs = []
    for a, b in paires:
        couleur_a, couleur_b = a.couleur, b.couleur        # couleurs figées avant l'observation
        gain_a = gain(couleur_a, couleur_b, cfg, a.prefere)
        gain_b = gain(couleur_b, couleur_a, cfg, b.prefere)
        a.observer(couleur_b, gain_a)
        b.observer(couleur_a, gain_b)
        # messages du succès du tour précédent, pour le partenaire de ce tour
        if a.regle.communique and a.couleur_gagnante is not None:
            b.recevoir_couleur(a.couleur_gagnante)
        if b.regle.communique and b.couleur_gagnante is not None:
            a.recevoir_couleur(b.couleur_gagnante)
        # succès de ce tour, à annoncer au prochain partenaire (None si on a perdu)
        a.couleur_gagnante = couleur_a if gain_a else None
        b.couleur_gagnante = couleur_b if gain_b else None
        joueurs += [a, b]

    # un agent qui n'a pas joué n'a rien appris : il garde sa couleur.
    for agent in joueurs:
        if not agent.tetu:
            agent.choisir_couleur(rng)

    # un agent peut oublier toute sa mémoire avec une certaine probabilité (remise à zéro)
    if cfg.proba_oubli > 0:
        for agent in agents:
            if rng.random() < cfg.proba_oubli:
                agent.oublier()
    return paires


def nb_rouges(agents):
    return sum(1 for a in agents if a.couleur == R)


# couleur portée par tous les agents non têtus, ou None s'il y en a deux
def couleur_commune(agents):
    couleurs = {a.couleur for a in agents if not a.tetu}
    return couleurs.pop() if len(couleurs) == 1 else None


# une partie complète avec une seule règle pour toute la population, jusqu'à la convergence
# ou max_tours. La partie n° « graine » utilise random.Random("42-graine") : la même pour toutes les règles.
def jouer_partie(regle_classe, cfg, graine=0):
    rng = random.Random(f"{cfg.seed}-{graine}")
    agents = creer_population(regle_classe, cfg, rng)
    part_rouge = nb_rouges(agents) / len(agents)
    historique = [nb_rouges(agents)]                          # état au départ (tour 0)
    gagnante = couleur_commune(agents)
    if gagnante:
        return Resultat(0, gagnante, part_rouge, historique)
    for t in range(1, cfg.max_tours + 1):
        jouer_tour(agents, rng, cfg)
        historique.append(nb_rouges(agents))
        gagnante = couleur_commune(agents)
        if gagnante:
            return Resultat(t, gagnante, part_rouge, historique)
    return Resultat(cfg.max_tours, None, part_rouge, historique)   # pas de convergence


# une partie par graine "42-0", "42-1", ... : les mêmes graines pour toutes les règles
def jouer_plusieurs(regle_classe, cfg):
    return [jouer_partie(regle_classe, cfg, s) for s in range(cfg.n_graines)]


# mesures sur un ensemble de parties
def resume(resultats):
    convergees = [r for r in resultats if r.convergee]
    tours = [r.tours for r in convergees]
    # la couleur qui gagne était-elle déjà majoritaire au départ ? (on écarte les 50/50)
    avec_majorite = [r for r in convergees if r.part_rouge_initiale != 0.5]
    majorite_gagne = sum((r.gagnante == R) == (r.part_rouge_initiale > 0.5) for r in avec_majorite)
    return {
        "parties": len(resultats),
        "convergees": len(convergees),
        "taux_convergence": len(convergees) / len(resultats),
        "tours_median": statistics.median(tours) if tours else None,
        "tours_moyen": statistics.mean(tours) if tours else None,
        "tours_min": min(tours) if tours else None,
        "tours_max": max(tours) if tours else None,
        "victoires_rouge": sum(r.gagnante == R for r in convergees),
        "victoires_bleu": sum(r.gagnante == B for r in convergees),
        "majorite_initiale_gagne": majorite_gagne / len(avec_majorite) if avec_majorite else None,
    }