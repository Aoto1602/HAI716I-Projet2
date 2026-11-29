# lancer depuis la racine du projet : python3 main.py --help
import argparse

import teeshirt
from regles.majorite_simple import MAJORITE_SIMPLE
from regles.communication_succes import COMMUNICATION_SUCCES
from regles.plus_forte_recompense_cumulee import PLUS_FORTE_RECOMPENSE_CUMULEE



from regles.imitation import IMITATION
from regles.win_stay_lose_shift import WIN_STAY_LOSE_SHIFT
from regles.majorite_seuil import MAJORITE_SEUIL

REGLES_ETAPE1 = [MAJORITE_SIMPLE, COMMUNICATION_SUCCES, PLUS_FORTE_RECOMPENSE_CUMULEE]
NOUVELLES_REGLES = [IMITATION, WIN_STAY_LOSE_SHIFT, MAJORITE_SEUIL]
REGLES_ETAPE2 = REGLES_ETAPE1 + NOUVELLES_REGLES

# toutes les règles par leur nom (attribut nom de la classe), pour --regles et --regle
REGLES = {regle.nom: regle for regle in REGLES_ETAPE2}


def afficher_protocole(cfg):
    print(f"Protocole : {cfg.nb_agents} agents, mémoire {cfg.memoire}, max {cfg.max_tours} tours, "
          f"graine de base {cfg.seed}, {cfg.protocole()}")


def nombre(valeur, fmt):
    return "-" if valeur is None else format(valeur, fmt)


# compare des règles sur les mêmes parties (graines "42-0" à "42-(n-1)")
def comparer_regles(regles, cfg):
    afficher_protocole(cfg)
    print(f"{cfg.n_graines} parties par règle (graines {cfg.seed}-0 à {cfg.seed}-{cfg.n_graines - 1})\n")
    print(f"{'règle':<32}{'convergées':>12}{'médiane':>9}{'moyenne':>9}{'min':>6}{'max':>6}"
          f"{'rouge':>7}{'bleu':>6}{'majorité gagne':>16}")
    for regle in regles:
        m = teeshirt.resume(teeshirt.jouer_plusieurs(regle, cfg))
        print(f"{regle.nom:<32}{m['convergees']:>8}/{m['parties']:<3}"
              f"{nombre(m['tours_median'], '.1f'):>9}{nombre(m['tours_moyen'], '.1f'):>9}"
              f"{nombre(m['tours_min'], 'd'):>6}{nombre(m['tours_max'], 'd'):>6}"
              f"{m['victoires_rouge']:>7}{m['victoires_bleu']:>6}"
              f"{nombre(m['majorite_initiale_gagne'], '.0%'):>16}")
    print("\nconvergées : tous les agents (non têtus) portent la même couleur avant max_tours")
    print("majorité gagne : part des parties gagnées par la couleur majoritaire au départ")


# une seule partie, tour par tour : nombre de rouges et une barre (R = rouge, . = bleu)
def montrer_partie(regle, cfg, graine):
    afficher_protocole(cfg)
    res = teeshirt.jouer_partie(regle, cfg, graine)
    print(f"Règle {regle.nom}, partie n° {graine} (graine {cfg.seed}-{graine})\n")
    largeur = 50
    for tour, rouges in enumerate(res.historique):
        barre = round(rouges / cfg.nb_agents * largeur)
        print(f"tour {tour:>4} : {rouges:>4} rouges  |{'R' * barre}{'.' * (largeur - barre)}|")
    if res.convergee:
        nom = "rouge" if res.gagnante == teeshirt.R else "bleu"
        print(f"\nTous en {nom} après {res.tours} tours.")
    else:
        print(f"\nPas de convergence en {res.tours} tours.")


def config_teeshirt(args):
    return teeshirt.Config(nb_agents=args.agents, memoire=args.memoire, max_tours=args.max_tours,
                           seed=args.seed, n_graines=args.graines, part_tetus=args.tetus,
                           anneau=args.anneau, asymetrique=args.asymetrique,
                           memoire_variable=tuple(args.memoire_variable) if args.memoire_variable else None,
                           proba_oubli=args.oubli)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="jeu du tee-shirt")
    parser.add_argument("commande", choices=["comparer", "partie"],
                        help="comparer : compare les règles sur plusieurs parties ; "
                             "partie : montre une partie tour par tour")
    parser.add_argument("--etape", type=int, choices=(1, 2), default=1,
                        help="comparer : 1 = règles du cours, 2 = règles du cours + nouvelles règles")
    parser.add_argument("--regles", nargs="+", choices=REGLES, metavar="REGLE",
                        help=f"comparer : règles à comparer (remplace --etape), parmi {', '.join(REGLES)}")
    parser.add_argument("--regle", choices=REGLES, default=MAJORITE_SIMPLE.nom, metavar="REGLE",
                        help=f"partie : règle jouée, parmi {', '.join(REGLES)}")
    parser.add_argument("--graine", type=int, default=0, help="partie : numéro de la partie montrée")
    parser.add_argument("--graines", type=int, default=100, help="comparer : nombre de parties par règle")
    parser.add_argument("--seed", type=int, default=42, help="graine de base des parties")
    parser.add_argument("--agents", type=int, default=100, help="taille de la population")
    parser.add_argument("--memoire", type=int, default=None, help="tours retenus par agent")
    parser.add_argument("--max-tours", type=int, default=1000, help="arrêt des parties sans convergence")
    parser.add_argument("--tetus", type=float, default=0.0, help="part de têtus (ex. 0.05)")
    parser.add_argument("--anneau", action="store_true", help="voisinage en anneau")
    parser.add_argument("--asymetrique", action="store_true", help="gains 3 / 2 selon la préférence")
    parser.add_argument("--memoire-variable", type=int, nargs=2, metavar=("MIN", "MAX"),
                        help="longueur de mémoire tirée au hasard entre MIN et MAX pour chaque agent")
    parser.add_argument("--oubli", type=float, default=0.0,
                        help="probabilité qu'un agent oublie toute sa mémoire à chaque tour (ex. 0.05)")
    args = parser.parse_args()

    if args.commande == "comparer":
        if args.regles:
            regles = [REGLES[nom] for nom in args.regles]
        else:
            regles = REGLES_ETAPE1 if args.etape == 1 else REGLES_ETAPE2
        comparer_regles(regles, config_teeshirt(args))
    elif args.commande == "partie":
        montrer_partie(REGLES[args.regle], config_teeshirt(args), args.graine)