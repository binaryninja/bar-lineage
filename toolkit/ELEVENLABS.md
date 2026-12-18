# ElevenLabs: what you can do with it

You have a Pro ElevenLabs key with every feature enabled, in `$ELEVENLABS_API_KEY`.

- **Never print it, echo it, or write it to a file.** Reference the variable, e.g.
  `curl -H "xi-api-key: $ELEVENLABS_API_KEY" ...`.
- **It spends real credits.** Music and sound effects cost more than speech. Cache every
  result (keep the request next to the file it produced) and don't regenerate without a reason.

API base: `https://api.elevenlabs.io`. Exact parameters: <https://elevenlabs.io/docs/api-reference>.

## Voices: there are thousands, so cast deliberately
| Need | Call |
|---|---|
| The account's own voices (53, each with a description) | `GET /v1/voices` |
| The voice library (thousands, searchable by gender, age, accent and use case) | `GET /v1/shared-voices?search=...&gender=...&accent=...&use_cases=...` |
| A brand-new voice from a description ("gravelly old robot bartender, warm, slow") | `POST /v1/text-to-voice/design` gives previews; save the one you like with `POST /v1/text-to-voice` |
| Your own performance, in another voice | `POST /v1/speech-to-speech/{voice_id}` (voice changer: keeps your timing and emotion) |

Give each character a distinct voice, and keep a cast list in your notes so everyone uses the same IDs.

## Speech
| Need | Call |
|---|---|
| One line | `POST /v1/text-to-speech/{voice_id}` with `model_id` |
| One line, plus character and word timings (captions, lip sync, animation cues) | `POST /v1/text-to-speech/{voice_id}/with-timestamps` |
| A whole multi-speaker scene in one natural take | `POST /v1/text-to-dialogue` with `inputs: [{text, voice_id}, ...]` |

Models (`GET /v1/models`):
- **`eleven_v4`, `eleven_v3`:** the most expressive. v3 takes inline audio tags such as `[laughs]`,
  `[whispers]`, `[sighs]`, `[excited]`, `[sarcastic]`, `[pause]`.
- **`eleven_multilingual_v2`:** steady and reliable.
- **`eleven_flash_v2_5`, `eleven_turbo_v2_5`:** fast and cheap, for drafts.

## Sound effects
`POST /v1/sound-generation` with `{"text": "...", "duration_seconds": 0.5–30, "prompt_influence": 0–1}`.
Describe it like a foley artist: "neon sign buzzing to life, two clicks then a hum", "glass slid
across a wooden bar", "rain on a window, inside a quiet room". Ambiences and loops work too.

## Music
- **Instrumental beds, themes and stingers in a style you describe:** `POST /v1/music` with
  `{"prompt": "...", "music_length_ms": ...}`.
- **A section-by-section composition plan first** (intro, verse, swell, outro, with their styles and
  lengths): `POST /v1/music/plan`. Edit the plan, then render it with `/v1/music`.

Great for a score that follows the story's beats.

## Clean-up and checks
- **Speech to text** (Scribe), to check a take says what the script says, or to build captions:
  `POST /v1/speech-to-text`.
- **Audio isolation:** strip noise from a recording with `POST /v1/audio-isolation`.
- **Dubbing:** translate a finished cut into another language, keeping the voices, with `POST /v1/dubbing`.
