# Browser

Le browser Live contient instruments, effets, drums, samples et presets.

## Workflow MCP
1. `search_browser` avec un nom court (`piano`, `reverb`, `kit`)
2. Prendre l'URI d'un item `loadable`
3. `load_instrument_or_effect` sur la piste cible

Préférer `search_browser` à un parcours manuel de `get_browser_tree`.
Limiter la catégorie (`instruments`, `sounds`, `drums`, `audio_effects`) pour des résultats plus propres.
