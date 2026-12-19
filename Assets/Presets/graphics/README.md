# Graphic prop examples

One file per Remotion template. **They contain placeholder data marked EXAMPLE: never render them for a real video.** Copy, replace every value with the clip's real data and its source, then:

```
python3 Integrations/Tools/remotion/render_graphic.py NumberCard --props my.json --style Styles/<id>/style-config.json --out Work/card.mp4
```
The renderer refuses charts without a source, unit or tone, one-value charts, negative bars, shares above 100% and photos without a credit. Which template for which moment: `References/Business-Playbook/04-visual-treatments.md`.
