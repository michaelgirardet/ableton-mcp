# Drop techno — recette de composition

## Objectif
Créer un drop techno 4 mesures à 128 BPM avec drums, basse et lead.

## Étapes
1. `set_tempo` → 128 BPM
2. `create_midi_track` → piste Drums, `search_browser` "808" ou kit techno, `create_clip` slot 0, 4 beats
3. `create_midi_track` → piste Bass, charger Wavetable/Analog, `add_notes_to_clip` motif basse
4. `create_midi_track` → piste Lead, riff 4 mesures
5. `set_scene_name` scene 0 → "Drop", `fire_scene` 0

## Mix (optionnel)
- Drum Buss ou Saturator sur drums
- EQ Eight sur basse : high-pass sous 40 Hz
