"""Update Mohsin's profile. Run with Python 3.10+ and GH_TOKEN. No packages needed.

On GitHub the scheduled workflow supplies its built-in token. The calendar
covers today and the preceding 364 UTC dates. Repositories and stars include
all owned public repos. Language bytes exclude forks and this profile repo.
Keep the HTML markers when editing README.md, and put one quote per line
in scripts/quotes.txt. Re-running on the same date keeps the same quote.
"""
import json
import os
import re
import textwrap
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
LOGIN = "mohsinapex"
LIME = "#d5ff3e"
MUTED = "#a5a7ad"
QUERY = """
query Profile($login: String!, $start: DateTime!, $end: DateTime!, $cursor: String, $first: Boolean!) {
  user(login: $login) {
    contributionsCollection(from: $start, to: $end) @include(if: $first) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 50, after: $cursor, privacy: PUBLIC, ownerAffiliations: [OWNER]) {
      pageInfo { hasNextPage endCursor }
      nodes {
        name isFork stargazerCount
        languages(first: 100, orderBy: { field: SIZE, direction: DESC }) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def request_page(variables):
    data = json.dumps(dict(query=QUERY, variables=variables)).encode()
    request = Request("https://api.github.com/graphql", data=data, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "User-Agent": "mohsinapex-profile",
        "Content-Type": "application/json",
    })
    for wait in (2, 6, None):
        try:
            with urlopen(request, timeout=25) as response:
                result = json.load(response)
            if result.get("errors"):
                raise ValueError(result["errors"][0]["message"])
            return result["data"]["user"]
        except (URLError, TimeoutError, ValueError):
            if wait is None:
                raise
            time.sleep(wait)


def get_stats(now):
    start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=364)
    variables = dict(login=LOGIN, start=start.isoformat(), end=now.isoformat(),
                     first=True, cursor=None)
    dates, stars, colors = {}, {}, {}
    sizes = Counter()
    while True:
        user = request_page(variables)
        if variables["first"]:
            for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
                for day in week["contributionDays"]:
                    dates[day["date"]] = int(day["contributionCount"])
        repos = user["repositories"]
        for repo in repos["nodes"]:
            name = repo["name"].lower()
            stars[name] = int(repo["stargazerCount"])
            if name == LOGIN or repo["isFork"]:
                continue
            for edge in repo["languages"]["edges"]:
                lang, color = edge["node"]["name"], edge["node"]["color"] or ""
                sizes[lang] += int(edge["size"])
                colors[lang] = color if re.fullmatch(r"#[0-9a-fA-F]{6}", color) else MUTED
        page = repos["pageInfo"]
        if not page["hasNextPage"]:
            break
        variables.update(first=False, cursor=page["endCursor"])
    # Never turn a truncated response into a chart full of zeroes.
    counts = [dates[(start.date() + timedelta(days=i)).isoformat()] for i in range(365)]
    return counts, stars, sizes, colors


def streaks(counts):
    current = longest = 0
    # Give today until midnight to contribute before resetting a streak.
    for n in (counts if counts[-1] else counts[:-1]):
        current = current + 1 if n else 0
        longest = max(current, longest)
    return current, longest


def languages(sizes, colors):
    if not sum(sizes.values()):
        return []
    groups = sizes.most_common(4)
    rest = sum(sizes.values()) - sum(size for _, size in groups)
    if rest:
        groups.append(("Other", rest))
    return [(name, n / sum(sizes.values()), colors.get(name, MUTED)) for name, n in groups if n]


def label(x, y, msg, size=14, color="#f6f5f0", weight=500, anchor="start", mono=False):
    family = "monospace" if mono else "Arial,sans-serif"
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="{family}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(msg))}</text>')


def rect(x, y, w, h, fill, radius=0, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" {extra}/>')


def svg(w, h, title, content):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{escape(title)}</title>
<style>
.bar {{transform-box:fill-box; transform-origin:center bottom; animation:rise .75s ease-out backwards}}
@keyframes rise {{from {{transform:scaleY(.08)}} to {{transform:scaleY(1)}}}}
.cursor {{animation:pulse 2.4s ease-in-out infinite}}
@keyframes pulse {{0%,100% {{opacity:1}} 50% {{opacity:.32}}}}
@media (prefers-reduced-motion:reduce) {{.bar,.cursor {{animation:none}}}}
</style>
{rect(0, 0, w, h, '#0e0e0e', 16)}
{''.join(content)}
</svg>
"""


def stats_card(today, counts, stars, sizes, colors, mobile=False):
    current, best = streaks(counts)
    langs = languages(sizes, colors)
    metrics = [("Contributions", sum(counts)), ("Current streak", current),
               ("Best streak", best), ("Stars", sum(stars.values())), ("Public repos", len(stars)),
               ("Active days", sum(n > 0 for n in counts))]
    alt = "Last 365 days · " + " · ".join(f"{k} {v}" for k, v in metrics)
    w, pad = (400, 20) if mobile else (880, 32)
    inner = w - pad * 2
    content = [
        rect(pad, 22, 9, 9, LIME, 1, 'class="cursor"'),
        label(pad+18, 31, "LAST 365 DAYS", 13, LIME, 700, mono=True),
        label(w-pad, 31, today.strftime("%d %b %Y").upper(), 13, MUTED, 500, "end", True)
    ]
    for i, (title, number) in enumerate(metrics):
        if mobile:
            x, y = [(20, 83), (146, 83), (277, 83), (20, 165), (146, 165), (277, 165)][i]
        else:
            x, y = [32, 197, 350, 491, 587, 735][i], 95
        unit = (" day" if number == 1 else " days") if i in (1, 2) else ""
        content += [label(x, y, f"{number:,}", 31 if mobile else 40, LIME if not i else "#f6f5f0", 700),
                    label(x, y+22, title, 13 if mobile else 15, MUTED)]
        if unit:
            content.append(label(x+len(str(number))*(18 if mobile else 23)+3, y, unit.strip(), 13, MUTED))
    y = 209 if mobile else 146
    recent = counts[-56:]
    content += [rect(pad, y, inner, 1, "#343434"),
                label(pad, y+28, "DAILY CONTRIBUTIONS", 12, MUTED, 600, mono=True),
                label(w-pad, y+28, "8 WEEKS", 12, MUTED, 600, "end", True)]
    step = inner/len(recent)
    for i, n in enumerate(recent):
        height = 3 if not n else max(5, round(64*n/max(recent)))
        x = round(pad+i*step, 2)
        color = LIME if n else "#353537"
        style = f'class="bar" style="animation-delay:{i*12}ms"' if n else ""
        content.append(rect(x, y+109-height, round(step*.73, 2), height, color, 1.5, style))
    for i in range(4):
        date = today - timedelta(days=55-i*18 if i != 3 else 0)
        content.append(label(pad+round(inner*i/3), y+130, date.strftime("%d %b"), 12, MUTED,
                             anchor=("start","middle","middle","end")[i], mono=True))
    y += 157
    if langs:
        x = pad
        for i, (name, ratio, color) in enumerate(langs):
            end = x + inner*ratio
            content.append(rect(round(x, 2), y, round(end-x, 2), 7, color))
            x = end
            pos = pad+(i%2)*182 if mobile else pad+int(i*inner/len(langs))
            line = y+33+(i//2)*26 if mobile else y+35
            pct = f"{ratio*100:.1f}".removesuffix(".0") + "%" if ratio >= .001 else "<0.1%"
            alt += f" · {name} {pct}"
            short = name[:12]+"…" if len(name)>13 else name
            content += [rect(pos, line-9, 9, 9, color, 5),
                        label(pos+15, line, short+" "+pct, 13 if mobile else 14)]
        y += 35 + ((len(langs)-1)//2)*26 if mobile else 35
    return svg(w, y+26, alt, content), alt


def quote_card(quote, mobile=False):
    w, pad, size = (400, 20, 20) if mobile else (880, 32, 27)
    lines = textwrap.wrap(quote, width=28 if mobile else 55)
    h = 70 + (size+7)*len(lines)
    content = [label(pad, 33, "QUOTE OF THE DAY", 13, LIME, 700, mono=True),
               label(w-pad, 35, "”", 38, LIME, 700, "end"),
               rect(pad, 47, w-2*pad, 1, "#38383a"),
               rect(pad, 47, 46, 2, LIME, 0, 'class="cursor"')]
    for i, part in enumerate(lines):
        content.append(label(pad, 55+(i+1)*(size+7)-4, part, size, weight=600))
    return svg(w, h, quote, content)


def picture(name, alt):
    return f'''<picture>
  <source media="(max-width: 600px)" srcset="./assets/{name}-mobile.svg">
  <img src="./assets/{name}.svg" width="100%" alt="{escape(alt)}">
</picture>'''


def replace(text, key, value):
    begin, end = f"<!-- {key} -->", f"<!-- /{key} -->"
    if text.count(begin) != 1 or text.count(end) != 1 or text.index(begin) > text.index(end):
        raise ValueError(f"Missing or duplicated README marker: {key}")
    return text[:text.index(begin)+len(begin)] + value + text[text.index(end):]


def save(today, stats, quote_date=None):
    path = ROOT / "README.md"
    readme = path.read_text(encoding="utf-8")
    quotes = [q.strip() for q in (ROOT / "scripts/quotes.txt").read_text(encoding="utf-8").splitlines() if q.strip()]
    quote = quotes[(quote_date or today).toordinal() % len(quotes)]
    images = {"quote": quote_card(quote), "quote-mobile": quote_card(quote, True)}
    readme = replace(readme, "quote", "\n"+picture("quote", quote)+"\n")
    if stats is not None:
        images["stats"], alt = stats_card(today, *stats)
        images["stats-mobile"], _ = stats_card(today, *stats, mobile=True)
        readme = replace(readme, "activity", "\n"+picture("stats", alt)+"\n")
        for name in ("apextunes", "apex-route", "apextunes.fm", "gestiq"):
            n = stats[1].get(name)
            readme = replace(readme, "stars:"+name, f" · ★ {n:,}" if n else "")
    for data in images.values():
        ET.fromstring(data)
    for name, data in images.items():
        (ROOT / f"assets/{name}.svg").write_text(data, encoding="utf-8")
    path.write_text(readme, encoding="utf-8")


def main():
    now = datetime.now(timezone.utc).replace(microsecond=0)
    try:
        stats = get_stats(now)
    except (URLError, OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print(f"GitHub statistics unavailable. Keeping the last snapshot. {error}")
        if "GITHUB_OUTPUT" not in os.environ:
            raise
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print("stale=true", file=output)
        stats = None
    save(now.date(), stats, now.astimezone(timezone(timedelta(hours=5))).date())


if __name__ == "__main__":
    main()
