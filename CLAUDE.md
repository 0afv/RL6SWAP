# Règles du projet

- Les `.exe` (installateurs Windows) sont toujours publiés dans les Releases GitHub, jamais ailleurs. Le workflow **Windows** les publie sur chaque push vers `main`.
- Publier directement sur `main` ; l'accès au dépôt est acquis.
- Ne jamais ajouter de mention de Claude dans les commits, pull requests ou contributions : pas de `Co-Authored-By`, pas de `Claude-Session`, pas de pied de page « Generated with Claude Code ». L'auteur git est le propriétaire du dépôt.
- Base : RocketSwap (C++ / Direct3D 11). Ne modifier que l'interface graphique, jamais le backend, les échanges, la peinture, le catalogue, les identifiants ni la configuration technique.
- Les modifications se font dans `scripts/prepare_rocketswap.py` (appliqué sur la révision figée de l'amont, voir README). Aucun compilateur Windows ici : le build se vérifie dans GitHub Actions.
