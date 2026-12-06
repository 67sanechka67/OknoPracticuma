"""Render one calculation as a self-contained, printable HTML report."""

from datetime import date
from html import escape


STYLE = """
:root {color-scheme:light; --ink:#172d32; --teal:#075e55; --muted:#435d60; --line:#c9d6d3}
* {box-sizing:border-box}
body {margin:0; color:var(--ink); background:#eef2ee; font:16px/1.5 "Segoe UI",Arial,sans-serif}
main {max-width:920px; margin:32px auto; padding:36px 44px; background:#fff}
header {display:flex; align-items:baseline; justify-content:space-between; gap:1rem;
        border-bottom:2px solid var(--ink); padding-bottom:12px}
h1 {font:600 clamp(2rem,5vw,3.2rem)/1.15 Georgia,serif; margin:0}
header time,.conditions,footer {color:var(--muted)}
.conditions {margin:20px 0 24px}
h2 {font:600 1.65rem/1.2 Georgia,serif; margin:30px 0 10px}
.pick {background:#e5f2ea; border-left:5px solid var(--teal); padding:15px 20px}
.pick h2 {margin:0 0 .4rem; font:600 1rem/1.4 "Segoe UI",Arial,sans-serif; color:var(--teal)}
.pick p {font:600 clamp(1.3rem,4vw,2rem)/1.3 Georgia,serif; margin:0}
table {border-collapse:collapse; width:100%; font-variant-numeric:tabular-nums}
th,td {padding:.72rem .5rem; border-bottom:1px solid var(--line); text-align:left}
thead th {font-size:.875rem; color:var(--muted); font-weight:600; background:#f3f6f3}
tbody th {font-weight:600}
footer {margin-top:24px; font-size:.9rem}
@media (max-width:650px) {
 main {margin:0; padding:24px 12px} header {display:block} header time {display:block; margin-top:.5rem}
 th,td {padding:.55rem .25rem; font-size:.85rem} thead th {font-size:.8rem}
}
@media print {body,main {background:white; margin:0} main {padding:0} tr {break-inside:avoid}}
"""


def html_report(result):
    rec = result["recommendation"]
    if rec:
        headline = f'{rec["start"]}–{rec["end"]} · {escape(rec["room"])}'
    elif result["rooms_eligible"] == 0:
        headline = "Нет аудиторий с нужной вместимостью и оборудованием"
    else:
        headline = "Нет свободного окна нужной длительности"
    rows = "".join(
        f'<tr><th scope="row">{escape(w["room"])}</th><td>{w["seats"]}</td>'
        f'<td>{w["start"]}–{w["end"]}</td><td>{w["minutes"]}</td><td>{w["latest_start"]}</td></tr>'
        for w in result["windows"]
    )
    table = f"""<table aria-label="Свободные интервалы">
<thead><tr><th scope="col">Аудитория</th><th scope="col">Мест</th><th scope="col">Свободна</th>
<th scope="col">Минут</th><th scope="col">Поздний старт</th></tr></thead>
<tbody>{rows}</tbody></table>""" if rows else ""
    features = ", ".join(map(escape, result["equipment"])) or "без требований к оборудованию"
    since, until = result["between"]
    day = date.fromisoformat(result["date"]).strftime("%d.%m.%Y")
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Окно практикума · {day}</title><style>{STYLE}</style></head>
<body><main><header><h1>Окно практикума</h1><time datetime="{result["date"]}">{day}</time></header>
<p class="conditions">Группа из {result["group"]} человек · {result["duration"]} мин · {since}–{until}<br>
Оснащение — {features}.</p>
<section class="pick"><h2>Ближайшее занятие</h2><p>{headline}</p></section>
<section><h2>Свободные окна ({len(result["windows"])})</h2>
<p>По вместимости и оборудованию подходит аудиторий — {result["rooms_eligible"]} из {result["rooms_total"]}.</p>
{table}</section><footer>Поздний старт — последнее время, когда занятие ещё целиком помещается в окно.
Все времена местные. Бронирование выполняет организатор.</footer></main></body></html>
"""
