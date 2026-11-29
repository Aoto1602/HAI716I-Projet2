# Partie 2 — Sujet B : le jeu du tee-shirt

HAI716I Projet 2 (partie 2). Une population d'agents doit se mettre d'accord sur une couleur de tee-shirt
sans chef ni vue d'ensemble. On compare plusieurs règles de mise à jour, puis on modifie le jeu.

Binôme : Hao LI, Aoto TAGA

## Lancer le code

Python 3.10 ou plus, sans bibliothèque externe.

**Toutes les commandes se lancent depuis le dossier `partie2/Jeu`** :

```bash
cd partie2/Jeu
python3 main.py --help
```

Deux commandes :

| Commande | Rôle |
|---|---|
| `comparer` | Joue 100 parties par règle et affiche un tableau : parties convergées, nombre de tours (médiane, moyenne, min, max), victoires du rouge et du bleu, part des parties gagnées par la couleur majoritaire au départ |
| `partie` | Joue une seule partie et l'affiche tour par tour (nombre de rouges et une barre) |

`comparer` et `partie` s'écrivent **sans tiret**. Les options commencent par `--` et peuvent être placées dans n'importe quel ordre.

## Reproductibilité

- Graine de base : `42` (option `--seed`).
- La partie numéro `k` utilise la graine `42-k`. `comparer` joue les parties `42-0` à `42-99`.
- Toutes les règles utilisent les mêmes graines : elles partent exactement de la même population.
- `partie --graine k` montre la partie numéro `k` du tableau de `comparer`.

Relancer une commande avec les mêmes options donne exactement les mêmes résultats.

## Paramètres par défaut (jeu de base)

| Paramètre | Option | Valeur par défaut |
|---|---|---|
| Taille de la population | `--agents` | 100 |
| Longueur de la mémoire | `--memoire` | illimitée |
| Nombre maximal de tours | `--max-tours` | 1000 |
| Nombre de parties | `--graines` | 100 |
| Graine de base | `--seed` | 42 |

Gains du jeu de base : 1 point si le partenaire porte la même couleur, 0 sinon.

## Étape 1 — règles du cours

Règles : majorité simple, communication sur succès, plus forte récompense cumulée (HCR).

| Commande | Résultat |
|---|---|
| `python3 main.py comparer --etape 1` | Règles du cours sur 100 parties |
| `python3 main.py partie --regle Communication_sur_succes --graine 0` | Une partie tour par tour |

## Étape 2 — nouvelles règles

Règles ajoutées : imitation, Win-Stay Lose-Shift, majorité à seuil.

| Commande | Résultat |
|---|---|
| `python3 main.py comparer --etape 2` | Toutes les règles sur 100 parties |
| `python3 main.py partie --regle Imitation --graine 0` | Une partie d'imitation (le nombre de rouges ne change pas) |
| `python3 main.py partie --regle Majorite_seuil --graine 0` | Une partie de majorité à seuil bloquée |

Pour ne comparer que certaines règles :

```bash
python3 main.py comparer --regles Communication_sur_succes Imitation
```

## Étape 3 — modifier le jeu

### Têtus

Une part des agents ne change jamais de couleur. Leur couleur est tirée au hasard. Une partie converge quand
tous les agents **non têtus** portent la même couleur.

| Commande | Résultat |
|---|---|
| `python3 main.py comparer --etape 2 --tetus 0.01` | 1 % de têtus |
| `python3 main.py comparer --etape 2 --tetus 0.05` | 5 % de têtus |
| `python3 main.py comparer --etape 2 --tetus 0.1` | 10 % de têtus |
| `python3 main.py comparer --etape 2 --tetus 0.25` | 25 % de têtus |
| `python3 main.py comparer --etape 2 --tetus 0.5` | 50 % de têtus |

### Gains asymétriques

Comme le jeu cinéma / concert du cours 4 : la moitié des agents préfère le rouge, l'autre moitié le bleu.
Même couleur : 3 points si c'est sa couleur préférée, 2 sinon. Couleurs différentes : 0.

| Commande | Résultat |
|---|---|
| `python3 main.py comparer --etape 2 --asymetrique` | Toutes les règles avec gains asymétriques |
| `python3 main.py partie --regle Plus_forte_recompense_cumulee --asymetrique --graine 0` | Une partie de HCR avec gains asymétriques |

### Mémoire

Deux changements, combinés :

   - la longueur de la mémoire, la même pour tous les agents : 5, 10, 50 tours ou illimitée (--memoire N ; sans l'option, la mémoire est illimitée) ;
   - la remise à zéro : à chaque tour, chaque agent a une probabilité d'oublier toute sa mémoire (--oubli P) : 0, 5 % ou 20 %.


| Commande | Résultat |
|---|---|
| `python3 main.py comparer --etape 2 --memoire 5` | Mémoire 5, sans remise à zéro |
| `python3 main.py comparer --etape 2 --memoire 5 --oubli 0.05` | Mémoire 5, remise à zéro 5 % |
| `python3 main.py comparer --etape 2 --memoire 5 --oubli 0.2`                                                              | Mémoire 5, remise à zéro 20 %                |
| `python3 main.py comparer --etape 2 --memoire 10`                                                                                                                          | Mémoire 10, sans remise à zéro                |
| `python3 main.py comparer --etape 2 --memoire 10 --oubli 0.05`                                                                                                                                                                           | Mémoire 10, remise à zéro 5 %                |
| `python3 main.py comparer --etape 2 --memoire 10 --oubli 0.2`                                                                                                                                                                                                                                         | Mémoire 10, remise à zéro 20 %                |
| `python3 main.py comparer --etape 2 --memoire 50`                                                                                                                                                                                                                                                                                                      | Mémoire 50, sans remise à zéro                |
| `python3 main.py comparer --etape 2 --memoire 50 --oubli 0.05`                                                                                                                                                                                                                                                                                                                                                       | Mémoire 50, remise à zéro 5 %                |
| `python3 main.py comparer --etape 2 --memoire 50 --oubli 0.2`                                                                                                                                                                                                                                                                                                                                                                                                                     | 	Mémoire 50, remise à zéro 20 %                |
| `python3 main.py comparer --etape 2`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | 	Mémoire illimitée, sans remise à zéro (jeu de base)                |
| `python3 main.py comparer --etape 2 --oubli 0.05`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | 	Mémoire illimitée, remise à zéro 5 %                |
| `python3 main.py comparer --etape 2 --oubli 0.2`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Mémoire illimitée, remise à zéro 20 %                |

Une mémoire propre à chaque agent (longueur tirée au hasard entre MIN et MAX) est aussi disponible, mais n'a pas été retenue pour les mesures : `python3 main.py comparer --etape 2 --memoire-variable 1 20`

### Voisinage

Les agents sont placés sur un anneau : chacun a deux voisins (gauche et droite). Dans un ordre aléatoire, chaque agent est apparié à un voisin libre tiré au hasard ; un agent sans voisin libre ne joue pas ce tour. La modification seule correspond à la mémoire illimitée (jeu de base) ; elle est aussi croisée avec les longueurs de mémoire de la modification précédente.

| Commande | Résultat |
|---|---|
| `python3 main.py comparer --etape 2 --anneau` | Anneau, mémoire illimitée (modification seule) |
| `python3 main.py comparer --etape 2 --anneau --memoire 5`                                              | Anneau, mémoire 5                |
| `python3 main.py comparer --etape 2 --anneau --memoire 10`                                                                                                       | 	Anneau, mémoire 10                |
| `python3 main.py comparer --etape 2 --anneau --memoire 50`                                                                                                                                                                 | Anneau, mémoire 50                |

## Organisation du code

| Fichier | Rôle |
|---|---|
| `teeshirt.py` | Le jeu : paramètres (`Config`), population, formation des paires, tours, parties, mesures |
| `Agent/agent.py` | Un agent : sa couleur et sa mémoire (couleurs vues, points gagnés) |
| `regles/` | Une règle de mise à jour par fichier |
| `main.py` | Ligne de commande |

## Journaux de bord

Un journal par étudiant, distinct de celui de la partie 1 :

- Hao LI: `Hao_LI_Journal.pdf`
- Aoto TAGA : `journal_de_bord_Aoto_TAGA_partie2.pdf`