# Examples: Asset Generation

**Beat:** at 15.0-18.3 s the speaker says "Their sales grew by 40% in three months."
→ `number_card.py --value "40%" --title "Sales growth in 3 months" --source "Source: bakery owner interview" --seconds 3 --out Assets/Generated-Assets/growth40.mp4`; plan entry `{start: 15.2, end: 18.0, file: …, stamp: ""}`.

**Beat:** "a bakery in Hyderabad" → `stock_search.py "bakery shop morning" --source pexels --kind video --dry-run` lists 6 clips; the agent opens frames, picks one, downloads it, logs "Pexels License", adds it at 6.8-9.0 s with stamp `BAKERY`.

**Beat:** "AWS" → no logo file supplied: the agent asks the user for the logo or permission to take it from the company's brand page; until then the beat shows the speaker.

<!-- business:v2 -->
## Example: "Their sales grew from 100 crore in 2010 to 500 crore in 2020"
`plan_beats` suggests `BarGrowth` (two values found, years found; missing: source). Props: `{"title": "Sales", "unit": "Rs crore", "tone": "growth", "items": [{"label": "2010", "value": 100}, {"label": "2020", "value": 500}], "source": "As stated by the speaker"}`. If the speaker later corrects the figure, the transcript wins and the graphic is re-rendered.
