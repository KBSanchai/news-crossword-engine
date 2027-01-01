"""Makes a playable page from a puzzle file:  python preview.py final/final-1.json  -> preview.html"""
import html
import json
import sys
from pathlib import Path

p = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
num = {(w["row"] - 1, w["col"] - 1): w["id"][:-1] for w in p["words"]}
cells = "".join(
    '<i></i>' if ch == "#" else f'<label>{num.get((r, c), "")}<input maxlength=1 data-a="{ch}" aria-label="row {r+1} column {c+1}"></label>'
    for r, row in enumerate(p["grid"]) for c, ch in enumerate(row))
clues = "".join(f"<h2>{d.title()}</h2>" + "".join(
    f'<p><b>{w["id"][:-1]}</b> {html.escape(w["clue"])} ({len(w["answer"])})</p>'
    for w in p["words"] if w["direction"] == d) for d in ("across", "down"))
Path("preview.html").write_text(f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width">
<title>News crossword {p["news_date"]}</title><style>
body{{font:16px/1.45 system-ui;max-width:860px;margin:24px auto;padding:0 16px;color:#1c2430;background:#f6f7f9}}
main{{display:flex;flex-wrap:wrap;gap:28px}}#g{{display:grid;grid-template-columns:repeat(9,38px);gap:2px;align-content:start}}
label{{position:relative;font-size:10px;background:#fff;border:1px solid #9aa5b1;height:36px;padding-left:2px}}
input{{position:absolute;inset:0;border:0;background:none;text-align:center;font:600 19px system-ui;text-transform:uppercase;width:100%}}
.ok{{background:#cdeccf}}.no{{background:#f6cfcb}}h2{{font-size:17px;margin:0 0 6px}}p{{margin:0 0 8px}}section{{flex:1;min-width:270px}}
button{{font:inherit;padding:8px 16px;margin-top:14px}}</style>
<h1>News crossword, {p["news_date"]}</h1><main><div><div id=g>{cells}</div><button>Check</button></div><section>{clues}</section></main>
<script>const a=[...document.querySelectorAll('input')];document.querySelector('button').onclick=()=>a.forEach(i=>
i.parentNode.className=i.value?(i.value.toUpperCase()==i.dataset.a?'ok':'no'):'')</script>""", encoding="utf-8")
print("Open preview.html in a browser")
