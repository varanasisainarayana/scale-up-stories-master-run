# Podcast and interview editing

The guest and host are the product. The edit makes a good answer *easier to receive*; it does not turn a conversation into a performance.

## Finding the moments (skill 02)
Look for a **self-contained exchange**: a question (or none) and an answer that makes sense with no earlier context.
Strong moments: specific advice with a reason; a failure told with detail; a surprising number or opinion; a before/after; a clear definition; a story with a turn; an emotional line. Weak: greetings, tangents, "as I said earlier", answers that need the previous question, name-dropping without a point, anything that turns misleading when cut (reject, per the clip guides).
Procedure: transcript -> candidate windows of 20-60 s on sentence boundaries -> score (`find_moments.py`: hook strength, self-containedness, density, question present, emotion words, numbers) -> agent reads the top candidates in context -> adjust edges to pauses -> check the first sentence works cold (add the question as on-screen text if the answer starts with "Yes, because...").
Include in each proposal: who speaks, the one-line point, why it works, what a viewer needs to know, any fact to confirm.

## Speakers and framing
- One speaker: crop-centre on the face, eyes about the upper third. Light push-in on emphasis (3-6%), reset on topic change.
- Two speakers on one wide camera (common): switch crop to the active speaker. **Automatic speaker detection is not built in**: `framing` keyframes are written by the agent from (a) the transcript's question/answer turns, (b) contact-sheet frames showing where each person sits, and (c) the user's note of who is who. Hard-cut between speakers only when the speaker changes and the new line is longer than ~1.5 s; short interjections ("right", "yes") stay on the main speaker.
- Two cameras provided separately: use the camera of the current speaker; keep reaction shots to < 1.2 s and only when meaningful.
- Split screen (two-shot stack) when both are reacting in a rapid exchange; max once per clip.
- Always keep faces inside the safe zone and out of the caption lane.

## Captions for conversation
Sentence case, medium-bold, 2 short lines, keywords lightly emphasised (colour, not size-jumps), placed in the lower safe zone below the chin line; never animate every word. Speaker name label (first time they speak, 2 s, small, no logo) is optional for interviews with a known guest.

## Pacing
- Tighten dead air > 0.5 s to ~0.2 s; remove false starts and long fillers ("uh", "you know") only when they do not change meaning and the cut is clean; keep the speaker's rhythm.
- A visual change every 5-8 s: a punch-in, a framing switch, a graphic or B-roll for a number or story. High-Retention: every 2-3 s.
- Open on the speaker with a hook text (the answer's point, not clickbait) in the first 0.5 s; start speaking immediately (no 0.5 s of silence).

## B-roll in podcasts
Low (<= 15-30%). Only to illustrate something specific the speaker names (a company, product, place, number), or to cover a necessary jump cut. Never on emotional or opinion moments.

## Audio
Voice clean-up as in `06-sound-design.md`; match levels of two speakers (loudnorm each side or `dynaudnorm`); optional very low podcast-bed music (-26 dB) or none; no SFX except a soft tick on a number graphic.

## Authenticity guardrails
Keep disagreements and hesitations that carry meaning. Do not cut a guest's qualification ("it depends") out of a claim. If trimming would change what someone *committed to*, extend the clip instead. Respect any off-the-record or sponsor constraints the user flags. Get the user's yes for clips of guests where the show agreement requires it.
