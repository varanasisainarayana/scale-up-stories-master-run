# Rules: Content Analysis

1. The transcript is the source of truth. Never add a claim, number, name or quote that was not said or given by the user.
2. Mark uncertainty, do not smooth it over: a mis-heard name or number goes in `uncertain` and in a question to the user.
3. Public facts the video states (statistics, dates, company figures) are flagged `needs_source`; they are not published as facts until a source is recorded or the user says "keep as spoken".
4. Never edit or delete the master video, script or case study.
5. Private figures (a client's revenue, a person's details) are flagged `private`; the user decides if they appear.
6. No language guessing: record the detected language and any code-mixing (for example Telugu with English) and keep original spellings of names.
7. Do not rank moments by what is "viral"; rank by clarity, standalone meaning and hook strength, and say why.

<!-- business:v2 -->
## Business content (v2)
- Facts are never marked verified by a script. Only the user or a cited source can do that.
- Do not infer facts the speaker did not state (revenue, dates, ownership, causes). Implied is not said.
- Claims about named people or companies (fraud, failure, wrongdoing) are recorded with their source and whether it is public record. No source: flag as "needs user confirmation" and stop the clip from using it as fact.
- A script that disagrees with the spoken transcript loses: record both, use the transcript, tell the user.
- Mixed-language segments keep their original words in the transcript; translation or Roman-script rendering is a separate field.
