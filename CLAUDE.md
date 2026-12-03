# Règles du projet

- Les `.exe` (installateurs Windows) sont toujours publiés dans les Releases GitHub, jamais ailleurs. Le workflow **Windows** les publie sur chaque push vers `main`.
- Publier directement sur `main` ; l'accès au dépôt est acquis.
- Ne jamais ajouter de mention de Claude dans les commits, pull requests ou contributions : pas de `Co-Authored-By`, pas de `Claude-Session`, pas de pied de page « Generated with Claude Code ». L'auteur git est le propriétaire du dépôt.
- L'interface se trouve dans `overlay/`, appliquée par `scripts/prepare_alxs.py` sur l'amont figé (voir README).
