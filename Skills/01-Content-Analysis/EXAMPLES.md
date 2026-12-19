# Examples: Content Analysis

**Request:** "Analyze this master video and script."
1. `mr.py new-project "Bakery response time"` → `P-20261220-bakery-response-time`
2. `mr.py set-input P-… master_video ~/Videos/bakery.mp4`; same for `script`.
3. `transcribe.py … --lang en` → 14 segments, 47.9 s. `pauses.py` → 5 pauses over 0.4 s.
4. `script_diff.py` → coverage 1.0, nothing dropped.
5. Report: "About how one bakery grew sales 40% by answering messages within five minutes. Best moments: M1 the 3-step system (14.9-34.2 s), M2 the opening hook (0-6.4 s). Please confirm: is '40 percent in three months' correct, and may the bakery be named? Not verified: the 40% figure has no source yet."

**Request with no script:** the agent writes `interview.md` ("Which brand name is spoken at 02:10, and how is it spelled? Who should watch this? What should they do afterwards?"), asks all questions in one message, and records the answers before moving on.

<!-- business:v2 -->
## Example: classifying a founder-collapse segment
Transcript excerpt: "He started the company in 2012 with two lakh rupees... by 2019 it had 800 employees... then the auditors found..." The draft says `founder_story` (cues: started, founder) with `company_success_failure` second; tone `investigative`. The agent confirms from context, writes segments (Background 0:00-2:10, Strategy 2:10-6:40, Problem 6:40-9:30), lists facts F1 (2012, two lakh rupees), F2 (800 employees, 2019) as `spoken`, `verified: false`, and asks: "Is the audit finding public record? Which source should I cite on screen?"
