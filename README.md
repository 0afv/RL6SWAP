# Nerox6Swap

Refonte graphique de [RocketSwap](https://github.com/RocketSwapDev/RocketSwap) (C++20, Direct3D 11). Seule l'interface change : le moteur, les échanges, la peinture, le catalogue et la communication avec Rocket League restent ceux de RocketSwap.

Ce dépôt ne contient pas le code de RocketSwap. `scripts/prepare_rocketswap.py` applique l'interface à une révision figée de l'amont (voir `.github/workflows/windows.yml`), en vérifiant que chaque texte attendu est présent.

## Ce que la surcouche modifie

- **Palette et géométrie** (`Theme.cpp`, `Theme.h`) : anthracite neutre, accent laiton, rayons plus serrés, mouvements plus rapides.
- **Typographie** (`Typography.cpp`, `Typography.h`) : IBM Plex Sans (licence OFL, fichiers dans `overlay/assets/fonts`), avec Segoe UI en secours. Inter n'est plus livrée.
- **Barre latérale** : signature Nerox6Swap, intitulés de groupes en capitales espacées.
- **Accueil** : accroche, tuiles d'accès rapide plus sobres.
- **Préférences par défaut** : accent laiton, fond animé désactivé.
- **Page RLBot** : pastilles d'état, barre d'outils qui passe à la ligne, cartes de bots animées au survol.
- **Navigation** : courte transition à chaque changement de page.
- **Dons et liens** : don via PayPal, carte de liens.
- **Nom affiché** : « Nerox6Swap » dans les textes visibles et le titre de la fenêtre.

Les identifiants techniques (dossier de données `RocketSwapRS`, noms des exécutables et des assistants, format des presets) ne changent pas.

## Compilation

Dans Actions, le workflow **Windows** récupère RocketSwap, applique la surcouche, télécharge les assistants précompilés depuis la dernière release de RocketSwap (`tools/get-helpers.ps1`), compile avec CMake et publie `Nerox6Swap-win-x64.zip` dans une release GitHub. Décompresser l'archive et lancer `Nerox6Swap\RocketSwap.exe`.

Les mises à jour automatiques de RocketSwap sont dirigées vers ce dépôt : elles ne trouvent ni paquet ni signature, donc elles n'installent jamais la version d'origine par-dessus Nerox6Swap.

## Licence

RocketSwap est sous GNU GPL v3. Les notices et crédits d'origine restent intacts. Projet dérivé non officiel, indépendant de Psyonix et d'Epic Games.
