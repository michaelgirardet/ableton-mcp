# Mixer

Chaque piste a volume, pan, mute, solo et sends vers les retours.

## Workflow MCP
- Volume : plage normalisée 0.0–1.0, environ 0.85 = 0 dB
- Pan : -1.0 gauche, 0 centre, 1.0 droite
- Sends : `set_track_send` vers return reverb/delay
- Devices : `get_device_parameters` puis `set_device_parameter(s)`

Baisser une piste trop forte avant d'ajouter des effets.
Les retours ne portent pas de clips : ils reçoivent les sends.
