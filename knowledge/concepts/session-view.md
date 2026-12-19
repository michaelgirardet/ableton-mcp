# Session View

La vue Session organise le morceau en pistes (colonnes) et scènes (lignes).

## Workflow MCP
- Une scène lance une rangée de clips (`fire_scene`)
- Nommer les scènes : Intro, Couplet, Refrain, Pont
- Un clip par étape, souvent 4 ou 8 mesures
- `get_scenes` avant de lancer pour vérifier l'occupation

Pour un arrangement linéaire, dupliquer ensuite les clips Session vers l'Arrangement.
