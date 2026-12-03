# Nerox6Swap

Application Windows de personnalisation de Rocket League, construite sur [ALXS-RL-Mod](https://github.com/ALXS-GitHub/ALXS-RL-Mod) (Tauri 2, Rust, React). Elle travaille uniquement sur les fichiers locaux du jeu, sans injection, et chaque modification est réversible.

Ce dépôt ne contient pas l'application complète : c'est une surcouche appliquée par `scripts/prepare_alxs.py` sur une révision figée de l'amont (voir `.github/workflows/windows.yml`).

## Contenu

- `overlay/src/` : pages et composants de l'interface Nerox6Swap, copiés sur l'arbre `src/` de l'amont ; les fichiers `locales/` sont fusionnés dans les traductions existantes.
- `theme/` : feuille de style (palette anthracite, accent laiton, polices système Bahnschrift et Segoe UI) et icône.
- `catalog/items.tsv` : référentiel des produits officiels (identifiants, noms, raretés).
- `scripts/prepare_alxs.py` : applique la marque, l'interface et les correctifs du moteur (catalogue, couleurs des decals, install Epic).

## Navigation

| Section | Pages |
|---|---|
| Vue d'ensemble | Accueil |
| Garage | Catalogue, Personnalisation, Échanges, Collection |
| Personnaliser | Configurations (presets), Couleurs d'équipe, Decals custom, Balle, Marketplace |
| Jeu | Jouer, Maps, Multi moddé, Tracker |
| Système | Extras, Paramètres |

La **collection locale** est stockée sur l'ordinateur et ne modifie pas l'inventaire Epic Games. Elle coexiste avec les **échanges**, qui restent le mécanisme d'application en jeu.

## Compilation

Dans Actions, lancer **Windows**. Le workflow applique la surcouche, compile Tauri et publie l'installateur dans une release GitHub (sur `main`).

Vérifications locales de l'interface (Linux possible) : copier l'amont dans un dossier, lancer `python3 scripts/prepare_alxs.py <dossier>`, puis `bun install`, `bun run build` et `bunx vitest run` dans ce dossier.

Le rendu en jeu (peintures, decals) ne peut être validé que sur Windows avec Rocket League.

## Licence

L'amont est sous GNU GPL v3. Les notices existantes restent intactes ; respecter les obligations de la GPL (dont la disponibilité du code source) avant toute distribution.

Projet dérivé non officiel, indépendant de Psyonix et d'Epic Games.
