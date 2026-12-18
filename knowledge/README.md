# Base de connaissances Ableton

Ce dossier contient des **fiches originales** pour l'agent (`chat_cli`) : devices, concepts Live, recettes de composition.

Il ne contient **aucun extrait du manuel Ableton**. Le manuel Live est protégé par le droit d'auteur et ne doit pas être redistribué dans ce dépôt.

## Usage local (optionnel)

Si tu disposes légalement du manuel, tu peux le convertir en Markdown et le placer ici, **sans le committer** :

```
knowledge/sources/ableton-live-12-manual.md
```

Puis extraire des notes locales (également ignorées par git) :

```bash
python scripts/extract_knowledge.py
```

Les extraits locaux vont dans `knowledge/local/`. L'agent les préfère s'ils existent, sinon il utilise les fiches publiques de ce dossier.
