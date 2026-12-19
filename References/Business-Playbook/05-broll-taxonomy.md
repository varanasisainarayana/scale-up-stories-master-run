# B-roll taxonomy

Selection is by meaning and context ("what is being claimed, and what would a viewer need to *see* to believe or feel it?"), then by availability and licence. Each category lists search phrases to try, what to avoid, and whether AI imagery is acceptable.

| Category | Use when the speaker discusses | Search phrases (stock) | Avoid | AI imagery |
|---|---|---|---|---|
| Corporate office | a company's day-to-day, teams, corporate culture | "open plan office working", "team meeting laptops", "office corridor" | Faces with visible logos of another brand; dated tech | Acceptable as atmosphere |
| Boardroom / meetings | decisions, negotiations, investors | "boardroom discussion", "handshake agreement", "presentation to investors" | Cliche handshake spam; mismatch of scale (global firm vs tiny shop) | Acceptable as atmosphere |
| Manufacturing / industrial | production, supply chain, scale | "factory assembly line", "warehouse logistics", "textile mill" | Showing a specific named plant with generic footage | Atmosphere only; real plant needs real footage |
| Retail / small business | shops, bakeries, local markets | "shopkeeper counter", "local market India", "bakery morning" | Foreign settings for Indian stories when locale matters | Atmosphere only |
| Company buildings / HQ | a named company's premises | real photos (press kit, Wikimedia with licence) | Generic skyscraper claiming to be their HQ | **No** (misleading) |
| Product demonstration | a named product | press-kit video/photos, official YouTube embeds only if licensed | Competitor products | **No** |
| Founders / executives | a named person | press photos with licence, user-supplied | AI faces, lookalikes | **No** |
| Historical | past events, old products, eras | public-domain archives (Wikimedia Commons, national archives), user-supplied | AI "historical" photos; misdated footage | **No** |
| Market and finance | stock moves, markets, money | "stock ticker screen", "currency notes counting", "trading floor" | Real tickers implying a specific stock move; real prices | Abstract only |
| Technology / infrastructure | software, cloud, telecom, logistics | "server room", "data centre", "network cables", "delivery drone" | Showing specific brand hardware as another brand | Atmosphere acceptable |
| Customers / consumers | demand, behaviour | "shoppers", "phone checkout", "queue" | Identifiable faces in sensitive contexts | Atmosphere acceptable |
| Abstract / metaphor | growth, risk, trust, collapse | "ascending steps", "domino falling", "chess pieces" | Over-literal puns | Acceptable, label illustrative |
| Documents / news | investigations, filings, headlines | redrawn mock documents (MockPage), real filings with source | Fake-looking "leaked" documents; unreadable text | **No fabricated documents** |
| Maps / places | geography, expansion | RouteMap with user/NE GeoJSON | Wrong borders; political sensitivity unreviewed | n/a (code-drawn) |

## Selection procedure (skill 05)
1. For the beat, write one sentence: *what must the viewer see?* and one: *what would be misleading to show?*
2. Choose category, choose `evidence` / `contextual` / `illustrative` label.
3. Search (Pexels, Pixabay via `stock_search.py`; Wikimedia Commons for historical/real; user's own library first). Look at frames of at least 3 candidates; discard watermarked, off-locale, off-era, wrong-scale, low-resolution (< style resolution), with legible third-party brand marks.
4. Check motion: prefer slow, steady shots; avoid shaky or jump-cut stock; trim to the beat length with a 0.2 s head/tail margin; for stills use a slow push (Ken Burns, max 8%).
5. Log source, licence, label.
6. Never reuse the same clip for different beats in one video; across a project avoid the same clip in more than 2 videos on the same account.

## AI-generated assets: procedure
Allowed (by the user's decision, 2026-12-19) where stock is unavailable, for `illustrative` / atmosphere only. Steps: write the prompt in the plan (`ai_prompt`), state the tool and cost, get the user's yes for that asset, generate, look at it (artifacts, garbled text, extra fingers, fake logos), log tool + prompt + date + terms, mark `illustrative`, and apply disclosure rules. Connectors that could generate (for example Canva's image tool, if the user connects it) are *unverified until used once*; MasterRun never assumes one exists.
