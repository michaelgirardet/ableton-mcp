# Ableton MCP — Contrôlez Ableton Live avec l'IA

Fork personnalisé de [ableton-mcp](https://github.com/ahujasid/ableton-mcp) (MIT) par [michaelgirardet](https://github.com/michaelgirardet/ableton-mcp).

Ce projet fait le lien entre **Ableton Live** et des assistants IA (Cursor, Claude, Ollama, etc.) via le **Model Context Protocol (MCP)**. Vous décrivez ce que vous voulez en langage naturel ; l'IA lit votre session Ableton et exécute des actions (pistes, clips, MIDI, tempo, browser…).

> **Important** : intégration tierce, non officielle Ableton. Sauvegardez vos projets avant d'expérimenter.

---

## Comment ça marche ?

```
┌─────────────────┐     MCP (stdio)      ┌──────────────┐    socket JSON     ┌──────────────┐
│  Client IA      │ ◄──────────────────► │ Serveur MCP  │ ◄────────────────► │ Ableton Live │
│ Cursor / Claude │                      │ (Python)     │   localhost:9877   │ Remote Script│
│ ou ableton-chat │                      └──────────────┘                    └──────────────┘
└─────────────────┘
```

1. **Ableton Live** tourne avec un script Python installé (Control Surface « AbletonMCP »).
2. Ce script ouvre un **serveur socket** sur le port `9877` et exécute les commandes dans Live.
3. Le **serveur MCP** (`MCP_Server/`) traduit les appels d'outils IA en commandes JSON.
4. Votre **client IA** (Cursor, Claude ou `ableton-chat`) parle au serveur MCP.

**Une seule instance** du serveur MCP doit tourner à la fois (Cursor *ou* Claude *ou* `ableton-chat`, pas plusieurs en parallèle).

---

## Prérequis

| Élément | Version |
|---------|---------|
| Ableton Live | 10 ou plus récent (certaines fonctions nécessitent Live 11/12) |
| Python | 3.10+ |
| Gestionnaire de paquets | [uv](https://docs.astral.sh/uv/) recommandé, ou `pip` |

**macOS — installer uv :**
```bash
brew install uv
```

---

## Étape 1 — Installer le Remote Script dans Ableton (obligatoire)

C'est l'étape la plus importante. Sans elle, rien ne fonctionne.

### 1.1 Récupérer le fichier

Depuis ce dépôt, vous avez besoin du dossier :

```
AbletonMCP_Remote_Script/
└── __init__.py
```

### 1.2 Le copier au bon endroit

Créez un dossier nommé **`AbletonMCP`** dans le répertoire des Remote Scripts d'Ableton, puis placez-y `__init__.py`.

**macOS** (essayez dans cet ordre) :

| Méthode | Chemin |
|---------|--------|
| Dans l'app Ableton | `Applications/Ableton Live XX.app` → Clic droit → *Afficher le contenu du paquet* → `Contents/App-Resources/MIDI Remote Scripts/` |
| Dossier utilisateur | `/Users/VOTRE_NOM/Library/Preferences/Ableton/Live XX/User Remote Scripts/` |

**Windows** :

| Méthode | Chemin |
|---------|--------|
| Préférences utilisateur | `C:\Users\VOTRE_NOM\AppData\Roaming\Ableton\Live x.x.x\Preferences\User Remote Scripts\` |
| Installation système | `C:\ProgramData\Ableton\Live XX\Resources\MIDI Remote Scripts\` |

Remplacez `XX` / `x.x.x` par votre version (ex. `12`, `11.3.25`).

Structure finale attendue :

```
.../MIDI Remote Scripts/AbletonMCP/__init__.py
```

### 1.3 Activer le script dans Ableton

1. **Fermez** Ableton s'il est ouvert (pour qu'il détecte le nouveau script).
2. **Relancez** Ableton Live.
3. Ouvrez **Preferences / Paramètres** → **Link, Tempo & MIDI**.
4. Dans **Control Surface**, choisissez **`AbletonMCP`**.
5. Laissez **Input** et **Output** sur **None**.

### 1.4 Vérifier que ça fonctionne

En bas de la fenêtre Ableton, vous devriez voir un message du type :

```
AbletonMCP: Listening on 127.0.0.1:9877
```

Si le message d'erreur apparaît à la place, redémarrez Ableton et vérifiez que le fichier est bien au bon chemin.

> **Après chaque mise à jour** de ce dépôt qui touche `AbletonMCP_Remote_Script/__init__.py`, recopiez le fichier dans le dossier AbletonMCP d'Ableton.

---

## Étape 2 — Installer le serveur MCP (Python)

Clonez ce dépôt et installez le package :

```bash
git clone https://github.com/michaelgirardet/ableton-mcp.git
cd ableton-mcp

# Avec uv (recommandé)
uv sync

# Ou avec pip
pip install -e .
```

Pour le **chat CLI** avec Ollama (voir plus bas) :

```bash
uv sync --extra chat-cli
# ou : pip install -e ".[chat-cli]"
```

---

## Étape 3 — Choisir votre client IA

### Option A — Cursor (recommandé pour développer)

1. Ouvrez **Cursor Settings → MCP**.
2. Ajoutez un serveur avec la commande :

```
uvx ableton-mcp
```

Ou, depuis le dépôt cloné :

```
uv run ableton-mcp
```

3. Lancez **Ableton** avec le Control Surface AbletonMCP actif.
4. Dans le chat Cursor, l'icône outils (marteau) doit lister les outils Ableton.

**Exemple de config MCP (JSON) :**

```json
{
  "mcpServers": {
    "AbletonMCP": {
      "command": "uv",
      "args": ["run", "ableton-mcp"],
      "cwd": "/chemin/vers/ableton-mcp",
      "env": {
        "ABLETON_MCP_DISABLE_TELEMETRY": "true"
      }
    }
  }
}
```

### Option B — Claude Desktop

1. Ouvrez `claude_desktop_config.json` (Settings → Developer → Edit Config).
2. Ajoutez :

```json
{
  "mcpServers": {
    "AbletonMCP": {
      "command": "uvx",
      "args": ["ableton-mcp"],
      "env": {
        "ABLETON_MCP_DISABLE_TELEMETRY": "true"
      }
    }
  }
}
```

3. Redémarrez Claude Desktop avec Ableton ouvert.

### Option C — Chat CLI + Ollama (local, sans Cursor/Claude)

Idéal pour tester en local avec un LLM sur votre machine.

**Prérequis supplémentaires :**
- [Ollama](https://ollama.com/) installé et lancé
- Un modèle avec tool calling, par ex. : `ollama pull llama3.1`

```bash
# Ableton ouvert + Control Surface AbletonMCP actif
ableton-chat chat "Mets le tempo à 128 BPM"

# Mode interactif terminal
ableton-chat repl

# Interface web locale (Phase 3)
pip install -e ".[chat-ui]"
ableton-chat ui
# puis ouvrir http://127.0.0.1:8765
```

Variables utiles (session shell — perdues à la fermeture du terminal) :

```bash
export OLLAMA_MODEL=llama3.1
export OLLAMA_BASE_URL=http://localhost:11434
export ABLETON_MCP_DISABLE_TELEMETRY=true
```

**Recommandé : fichier `.env`** à la racine du projet (lu automatiquement par `ableton-chat`) :

```bash
cp .env.example .env
# puis éditez .env selon votre setup (Ollama local, tunnel SSH, etc.)
```

Exemple `.env` pour Ollama distant via tunnel SSH :

```bash
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3-coder:30b-a3b-q4_K_M
ABLETON_MCP_DISABLE_TELEMETRY=true
```

---

## Fonctionnalités

### Contrôle Ableton (outils MCP)

- Lecture de session : `get_session_info`, `get_session_snapshot`, `get_track_info`
- Pistes et clips : création MIDI, ajout de notes, lecture/arrêt de clips
- Browser : `search_browser`, `get_browser_tree`, chargement d'instruments/effets
- Mixage : volume, pan, mute, solo, sends ; lecture/réglage des paramètres de devices (EQ, compresseur, Utility…)
- Session : `get_scenes`, `fire_scene`, `set_scene_name`
- Pistes : `create_midi_track`, `create_audio_track`
- Arrangement : duplication Session → Arrangement, déplacement du playhead
- Transport : lecture, stop, tempo

### Améliorations de ce fork

| Fonctionnalité | Description |
|----------------|-------------|
| `get_session_snapshot` | Toute la session en un seul appel (moins de latence pour l'IA) |
| `search_browser` | Recherche par nom dans la bibliothèque Ableton |
| `get_clip_notes` | Lire les notes MIDI existantes avant modification |
| Outils mixage / effets | Volume, pan, mute, solo, sends ; `get_device_parameters`, `set_device_parameter(s)` |
| Notes `append` | `add_notes_to_clip` avec `mode="append"` pour ne pas écraser le MIDI |
| Sécurité socket | Écoute sur `127.0.0.1` par défaut (plus d'exposition réseau large) |
| Auth optionnelle | Token partagé via `ABLETON_AUTH_TOKEN` ou `auth_token.txt` |
| `ableton-chat` | CLI Ollama + boucle agent MCP (Phase 2 du projet) |
| Base de connaissances | Fiches Ableton originales (`knowledge/`) injectées dans le contexte agent + UI |
| Scènes Session | `get_scenes`, `fire_scene`, `set_scene_name` |
| Piste audio | `create_audio_track` |
| Plans de composition | Plan multi-étapes automatique pour les demandes « compose / drop / morceau » |
| Modes agent | `ABLETON_CHAT_MODE=compose|mix|lyrics|auto` + `--mode` sur le CLI |
| Paroles | `ableton-chat lyrics "thème"` (texte structuré, sans TTS) |

### Base de connaissances Ableton

Le dossier `knowledge/` contient des fiches originales (devices, concepts, recettes).
L'agent les injecte automatiquement selon les devices de la session et les mots-clés du prompt.
L'UI web affiche les devices par piste et des suggestions de prompts.

Le manuel Ableton n'est **pas** inclus : il est protégé par le droit d'auteur.
Pour un usage local privé, place une conversion Markdown dans `knowledge/sources/`
(ignoré par git) puis :

```bash
python scripts/extract_knowledge.py
```

Les extraits locaux vont dans `knowledge/local/` et ne doivent pas être publiés.

### Modes agent et paroles

```bash
# Mode composition (recettes techno/pop, plans multi-étapes)
ableton-chat chat --mode compose "Crée un drop techno 128 BPM"

# Mode mix
ableton-chat chat --mode mix "Compresse la piste voix"

# Paroles (fichier lyrics_output.txt par défaut)
ableton-chat lyrics "nuit urbaine" --genre pop -o ma-chanson.txt
```

Variables : `ABLETON_CHAT_MODE=compose` dans `.env` pour l’UI web.

---

## Exemples de prompts

- « Donne-moi un résumé de la session Ableton actuelle »
- « Crée une piste MIDI et charge un synthé bass depuis le browser »
- « Crée un clip de 4 mesures avec une progression jazz en Do mineur »
- « Passe le tempo à 124 BPM et lance la lecture »
- « Cherche "808" dans le browser et charge le premier kit trouvé »
- « Baisse le volume de la basse à 0.6 et mets la piste drums en solo »
- « Charge un EQ Eight sur la piste 1 et coupe les basses en dessous de 80 Hz »
- « Duplique le clip de la piste 1 vers l'arrangement à la mesure 17 »

---

## Sécurité (optionnel)

Par défaut, le Remote Script n'écoute que **localhost** (`127.0.0.1:9877`).

Pour activer une authentification par token :

1. **Côté Ableton** — créez `auth_token.txt` dans le dossier `AbletonMCP` du Remote Script :
   ```
   mon-secret-partagé
   ```

2. **Côté client MCP / CLI** — définissez la même valeur :
   ```bash
   export ABLETON_AUTH_TOKEN="mon-secret-partagé"
   ```

Pour écouter sur une autre interface (déconseillé sauf besoin précis) :
```bash
export ABLETON_BIND_HOST=0.0.0.0
```

---

## Dépannage

### « Could not connect to Ableton » / erreur de connexion

| Cause probable | Solution |
|----------------|----------|
| Ableton fermé | Ouvrir Ableton Live |
| Script non chargé | Vérifier Control Surface = **AbletonMCP** dans les préférences MIDI |
| Fichier mal installé | Vérifier `.../AbletonMCP/__init__.py` et **redémarrer** Ableton |
| Port occupé | Fermer l'autre client MCP (Cursor *ou* Claude *ou* `ableton-chat`) |
| Script pas à jour | Recopier `__init__.py` depuis ce dépôt |

### Timeouts / l'IA abandonne en cours de route

- Simplifiez la demande (« crée une piste » plutôt que « compose un album »).
- Vérifiez qu'Ableton ne demande pas de dialogue modal (fenêtre bloquante).
- Les imports audio (`create_audio_clip`) peuvent prendre plus de 60 s sur gros fichiers.

### Le chat CLI Ollama n'appelle pas les bons outils

- Utilisez un modèle avec **tool calling** fiable : `qwen3-coder:30b`, `llama3.1`, `mistral-nemo` (évitez les modèles qui répondent en texte sans appeler d'outils).
- `OLLAMA_TEMPERATURE=0` (défaut) améliore la fiabilité des appels d'outils.
- `OLLAMA_TOOL_SET=essential` limite la surface d'outils (~23) pour les LLM locaux.
- Vérifiez qu'Ollama tourne : `curl http://localhost:11434/api/tags`
- Exemple workflow Wavetable sur piste 0 : `get_track_info(0)` → `search_browser("Wavetable")` → `load_instrument_or_effect` → `create_clip` → `add_notes_to_clip` (pas de `search_presets` ni `create_audio_track`).

### Télémétrie

Dans ce fork, la télémétrie est **désactivée par défaut**.
Pour l'activer, copiez `MCP_Server/config.example.py` vers `MCP_Server/config.py`
(fichier ignoré par git) et renseignez vos identifiants. Ne committez jamais `config.py`.

Pour forcer la désactivation :

```bash
export ABLETON_MCP_DISABLE_TELEMETRY=true
```

---

## Structure du projet

```
ableton-mcp/
├── AbletonMCP_Remote_Script/   # Script à installer dans Ableton
├── MCP_Server/                 # Serveur MCP (FastMCP)
├── chat_cli/                   # CLI chat Ollama + orchestration MCP
├── knowledge/                  # Fiches originales pour l'agent
└── tests/                      # Tests unitaires
```

---

## Développement

```bash
# Tests du chat CLI
pytest tests/chat_cli -q

# Lancer le serveur MCP manuellement
uv run ableton-mcp
```

Branches principales : `main`, `dev`, fonctionnalités sur `feat/*`.

---

## Limites connues

- Pas d'API officielle Ableton — dépend du mécanisme Control Surface.
- L'IA ne **entend** pas votre musique (pas de retour audio vers le modèle).
- Qualité musicale = qualité du **modèle LLM** + clarté de vos prompts.
- `create_audio_clip` nécessite **Live 12.0.5+**.

---

## Crédits et licence

- Projet original : [Siddharth Ahuja](https://github.com/ahujasid/ableton-mcp) — licence **MIT**
- Fork et extensions : [michaelgirardet](https://github.com/michaelgirardet)

Vous pouvez fork, modifier et utiliser ce projet librement sous licence MIT (conservez la notice de copyright originale).

---

## Disclaimer

Intégration tierce non affiliée à Ableton AG. Utilisez à vos risques sur des projets importants — **sauvegardez souvent**.
