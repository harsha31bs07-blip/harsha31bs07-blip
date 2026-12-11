"""Render the profile README activity card: recently pushed public repos as an SVG.

Run by .github/workflows/activity.yml; prints the SVG to stdout.
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone

USER = os.environ.get('GH_USER', 'harsha31bs07-blip')
TOKEN = os.environ.get('GITHUB_TOKEN', '')
SKIP = {USER, 'uptime-pings', 'fencepost-support'}  # infra / support repos

BG, EDGE, INK, MUTED, DIM = '#12100e', '#3a322b', '#f3ece2', '#b5aa9c', '#7d7369'
AMB, SAGE, CLAY = '#f5a524', '#8fbf88', '#e07a5f'
LANG = {'TypeScript': AMB, 'Python': SAGE, 'C++': CLAY, 'Kotlin': '#c9a77a', 'HTML': '#a3826a'}
MONO = "'JetBrains Mono', 'SF Mono', 'Cascadia Code', Consolas, 'DejaVu Sans Mono', monospace"


def get(url):
    req = urllib.request.Request(url, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-card'})
    if TOKEN:
        req.add_header('Authorization', f'Bearer {TOKEN}')
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def ago(iso, now):
    d = (now - datetime.fromisoformat(iso.replace('Z', '+00:00'))).days
    return 'today' if d == 0 else ('1 day ago' if d == 1 else f'{d} days ago')


def main():
    now = datetime.now(timezone.utc)
    repos = get(f'https://api.github.com/users/{USER}/repos?sort=pushed&per_page=50&type=owner')
    mine = [r for r in repos if not (r['fork'] or r['private'] or r['archived'] or r['name'] in SKIP)]
    top = mine[:5]
    rows = []
    for i, r in enumerate(top):
        y = 112 + i * 36
        lang = r.get('language') or 'Markdown'
        c = LANG.get(lang, DIM)
        rows.append(
            f'  <g class="r" style="animation-delay:{.2 + i * .08:.2f}s">'
            f'<rect x="48" y="{y - 11}" width="10" height="10" fill="{c}"/>'
            f'<text x="72" y="{y}" fill="{INK}" style="font-size:16px;font-weight:700">{esc(r["name"])}</text>'
            f'<text x="430" y="{y}" fill="{MUTED}" style="font-size:14px">{esc(lang)}</text>'
            f'<text x="812" y="{y}" fill="{DIM}" style="font-size:14px;text-anchor:end">{ago(r["pushed_at"], now)}</text></g>')
    h = 112 + len(top) * 36 + 30
    names = ', '.join(r['name'] for r in top)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{h}" viewBox="0 0 860 {h}" role="img" aria-labelledby="t">
  <title id="t">Recently pushed public repositories: {esc(names)}. {len(mine)} projects. Updated {now:%Y-%m-%d}.</title>
  <defs><pattern id="d" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{INK}" stroke-opacity=".035"/></pattern></defs>
  <style>
    text {{ font-family: {MONO}; white-space: pre; }}
    .r {{ opacity: 0; animation: up .5s steps(4) forwards; }}
    @keyframes up {{ to {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ .r {{ animation: none; opacity: 1; }} }}
  </style>
  <rect x="1" y="1" width="858" height="{h - 2}" rx="8" fill="{BG}" stroke="{EDGE}" stroke-width="1.5"/>
  <rect x="1" y="1" width="858" height="{h - 2}" rx="8" fill="url(#d)"/>
  <rect x="1" y="1" width="6" height="{h - 2}" fill="{SAGE}"/>
  <text x="48" y="54" fill="{INK}" style="font-size:15px"><tspan fill="{AMB}">$</tspan> git log --recent --repos</text>
  <text x="812" y="54" fill="{DIM}" style="font-size:12px;text-anchor:end">{len(mine)} projects · updated {now:%Y-%m-%d}</text>
  <line x1="48" y1="74" x2="812" y2="74" stroke="{EDGE}"/>
{chr(10).join(rows)}
</svg>
"""
    sys.stdout.buffer.write(svg.encode('utf-8'))


if __name__ == '__main__':
    main()
