# Sound design

Audio serves the speaker. Everything here is a *starting default*; the final check is by ear on phone speakers and earbuds.

## Voice first
1. Clean: high-pass 80 Hz, light denoise (`afftdn`, never aggressive: artefacts are worse than hiss), gentle compression (2-3:1).
2. Normalise the *final mix* to -14 LUFS integrated, true peak <= -1.5 dBTP (platforms re-normalise; quieter than -16 sounds weak, hotter than -12 gets squashed).
3. Never process the voice so far that it sounds synthetic. If the source is bad (echo, clipping), flag it to the user in QA; do not hide it with music.

## Music
| Category (folder) | Mood | Suits | Tempo guide |
|---|---|---|---|
| `cinematic` | tension, scale, weight | Documentary, failures, history | 60-90 BPM or beatless; slow swells |
| `documentary` | curious, thoughtful, warm | Case studies, analysis | 70-100; light piano/strings/ambient |
| `corporate` | clean, confident, neutral | Editorial, Minimal, Explainer | 95-120; soft pulse; no vocals |
| `inspirational` | rising, hopeful | Entrepreneurial, lessons | 80-110; builds |
| `podcast` | unobtrusive, textured | Podcast styles | beat-light, low-fi, 85-100; or none |
| `suspense` | unease, investigation | Investigative | sparse low drones, ticks, pulses |
| `upbeat` | energetic, punchy | Fast Business, High-Retention | 110-130 |
Rules: instrumental only (lyrics fight speech); loop-safe; no recognisable famous melodies; one track per video (change tracks only across a deliberate tone change, with a 1 s crossfade); start music *after* the hook's first beat or let it start soft (fade-in 0.4 s); fade out over the last 1 s.
Level: sits roughly **-18 to -25 dBFS** under speech at -14 LUFS; ducks a further **6-9 dB** (research: mixers chose about 9 +/- 3 LU) while the speaker talks; rises 2-3 dB in speech gaps and in graphic-only moments. Style config: `audio.music_db` (bed level), `audio.duck_db` (extra duck), `audio.music_arc`.
**Emotional progression (`music_arc`)**: `flat` (bed), `build` (gain rises ~4 dB across the clip toward the result), `swell_end` (small lift at the lesson), `drop_on_emotion` (music cut or low when the speaker's emotion peaks; set via plan `music_drop` ranges).
**Sync:** cut on speech, not on the beat, unless a style is beat-led (Fast Business); where a graphic lands, a soft hit may be placed on the nearest beat within 0.15 s.

## Sound effects (SFX)
| Kind | Use | Level vs voice | Density |
|---|---|---|---|
| `whoosh_soft` | B-roll/graphic in or out | -14 to -18 dB re. voice peak | on graphic/B-roll starts only, never on every cut |
| `whoosh_fast` | hard cut, pattern interruption in high-pace styles | -14 dB | at most 1 per 3 s |
| `tick` | each count-up or timeline step | -20 dB | per step |
| `pop` | text emphasis, stamp appears | -18 dB | rare |
| `impact_low` | the key number/decision (the "peak") | -12 dB | at most 1-2 per clip |
| `riser` | 1-2 s into an impact; suspense | build to -14 dB | rare |
| `swell` | lesson/ending | -20 dB | once |
| `room_tone` / ambience | under B-roll, cinematic | -34 dB | continuous, optional |
Rules: SFX never cover a spoken word's start; none in podcast-serious styles except a very soft tick on graphics; no cartoon sounds; no sound for ordinary captions; if you are unsure, remove it. The generated starter set in `Assets/Audio/SFX/` is original (made with FFmpeg) and free of licence issues; replace with licensed library SFX for a richer sound.

## Silence and pauses
- Podcast/High-retention: shorten silent gaps longer than `editing.tighten_pauses` (default 0.35-0.5 s) to ~0.2 s; keep the *breath before an answer*.
- Documentary/Entrepreneurial: preserve deliberate pauses (they carry weight); only trim > 1.2 s.
- Never cut inside a word or remove a pause that carries emotion or a punchline.
- Add 60-80 ms of room tone or music under every cut to avoid dead-silence clicks.

## Delivery checks (skill 07)
Integrated loudness within 1.5 LU of target; true peak <= -1; no clipping; music not audible as lyrics; speech intelligibility acceptable at -22 dB music; no long digital silence.
