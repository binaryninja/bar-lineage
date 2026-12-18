# Cast (ElevenLabs voice IDs) — Fable
| Character | Voice | voice_id | model |
|---|---|---|---|
| Narrator | Lily (velvety British) | pFZP5JQG7iQjIQuC4Bku | eleven_v3 |
| Bartender (the User) | Jeremy (user's own voice; was Roger) | mIUyP76jgbo66riDJK6m | eleven_v3 |
| Neon | designed "Neon (bar4)" — bright, quick, playful | IxmWj8KacluVygnBAbPh | eleven_v3 |
| Fable | designed "Fable (bar4)" — warm, wry storyteller | lCRGRkL8hSvyCK0gosFc | eleven_v3 |
| Astra | designed "Astra (bar4)" — calm, crisp, deadpan | vJz7FP0ctNmfalcl89rt | eleven_v3 |

Lines: audio/lines.json (source, with v3 tags) → audio/lines/*.mp3 (+ .json alignment, cached by hash).
Timeline: audio/timings.json (start/end/speaker/clean text/word timings per line, beat spans), audio/dialogue_stem.wav (180.000 s, 48 kHz).
Tools: audio/tools/gen_lines.py, stt_check.py (Scribe verification), build_timeline.py.

## Sound deliverables (v1)
- audio/mix_v1.wav (180.000 s, 48 kHz/24-bit, -16.2 LUFS, -1.3 dBTP) and audio/mix_v1.m4a
- audio/stems/{dialogue,music,sfx}.wav (float, 180 s) — sum = stems/mix_premaster.wav (before +2.7 dB/limiter)
- audio/timings.json: lines (word timings), beats, sfx_cues (name/start/dur), music parts
- Score: music/plan_a (0–125.9, lo-fi jazz bar, intro→wake→rules→groove→montage), hard-cut by the crash; plan_b (132.5–178.6, rebuild→playback swell→Rhodes outro)
- SFX sources and prompts: audio/sfx/sfx.json. Mixer: audio/tools/mix.py
- Verified: Scribe on the full mix recovers every line + [record scratching] [glass shattering] [glass clinking]

## Stereo v2 (supersedes v1 for the final)
- audio/mix_v2.wav (stereo 48k/24-bit, 180.000 s, -16.1 LUFS, -1.45 dBTP) + mix_v2.m4a; stems/{dialogue,music,sfx,mix_premaster}_st.wav
- Pans match Neon's wide shot: Neon -0.38 (L), Fable/narrator 0, bartender +0.05, Astra +0.38 (R); window/neon sign/rain bias L, chalk L, Blender + jukebox R, chat pings from whoever posts. Timing identical to v1. Mixer: audio/tools/mix_stereo.py

## v3 (current final) — bartender re-voiced
- Bartender = **Jeremy** (account voice mIUyP76jgbo66riDJK6m), per the user's answer to ask #12. Lines L08, L09, L35 regenerated with eleven_v3; starts unchanged, no stretch needed (refit via tools/refit_lines.py → lines/*_fit.wav).
- audio/mix_v3.wav (+ .m4a), stereo, 180.000 s, -16.2 LUFS / -1.45 dBTP. Every other sample identical in timing to v2. timings.json ends/words updated for L08 (39.579), L09 (47.354), L35 (162.567); glow_curves.json regenerated.
