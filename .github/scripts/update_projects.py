import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "Vankudoth-Sunil-Kumar")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

LANG_COLORS = {
    "Python": "#60a5fa",
    "Jupyter Notebook": "#ea580c",
    "C++": "#f43f5e",
    "C": "#94a3b8",
    "JavaScript": "#facc15",
    "TypeScript": "#38bdf8",
    "HTML": "#f97316",
    "CSS": "#a855f7",
}


def fetch_json(url: str):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def time_ago(iso_str: str) -> str:
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    diff = datetime.now(timezone.utc) - dt
    days = diff.days
    if days == 0:
        hours = diff.seconds // 3600
        return f"{hours}h ago" if hours > 0 else "just now"
    if days < 30:
        return f"{days}d ago"
    months = days // 30
    if months < 12:
        return f"{months}mo ago"
    return f"{days // 365}y ago"


def escape_xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def truncate(text: str, max_len: int) -> str:
    return text if len(text) <= max_len else text[: max_len - 3] + "..."


def build_card(repo: dict, x: int, y: int) -> str:
    name = repo["name"]
    desc = repo.get("description") or "No description provided."
    lang = repo.get("language") or "Code"
    stars = repo.get("stargazers_count", 0)
    updated = time_ago(repo["pushed_at"])
    color = LANG_COLORS.get(lang, "#38bdf8")

    # Fetch language breakdown for the donut chart
    pct = 100
    try:
        langs = fetch_json(repo["languages_url"])
        total = sum(langs.values())
        if total > 0 and lang in langs:
            pct = max(1, round((langs[lang] / total) * 100))
    except Exception:
        pass

    dash = round((pct / 100) * 151)
    pill_w = max(46, len(lang) * 7 + 20)
    dot_color = "#4ade80" if "d ago" in updated or "h ago" in updated else "#64748b"

    return f"""  <g transform="translate({x}, {y})">
    <rect width="410" height="168" rx="12" fill="#0b111e" fill-opacity="0.85" stroke="#1e293b" stroke-width="1.2"/>
    <line x1="0" y1="30" x2="410" y2="30" stroke="#1e293b" stroke-width="1"/>
    <text x="16" y="20" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">• {escape_xml(truncate(name, 40))}</text>
    <circle cx="392" cy="15" r="4" fill="{dot_color}"/>

    <text x="16" y="62" fill="#60a5fa" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="16" font-weight="700">{escape_xml(truncate(name, 26))} _</text>
    <text x="16" y="88" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">{escape_xml(truncate(desc, 42))}</text>

    <rect x="16" y="108" width="{pill_w}" height="22" rx="11" fill="#0f172a" stroke="#334155" stroke-width="1"/>
    <text x="{16 + pill_w // 2}" y="123" text-anchor="middle" fill="#cbd5e1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">{escape_xml(lang)}</text>

    <text x="16" y="150" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">★ {stars}   updated {updated}</text>

    <circle cx="348" cy="100" r="24" fill="none" stroke="#1e293b" stroke-width="6"/>
    <circle cx="348" cy="100" r="24" fill="none" stroke="{color}" stroke-width="6" stroke-dasharray="{dash} 151" stroke-linecap="round" transform="rotate(-90 348 100)"/>
    <text x="348" y="104" text-anchor="middle" fill="#e2e8f0" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700">{pct}%</text>
  </g>"""


def main():
    repos = fetch_json(
        f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=10&type=owner"
    )
    filtered = [r for r in repos if not r.get("fork") and r["name"] != USERNAME][:4]

    positions = [(28, 76), (462, 76), (28, 264), (462, 264)]
    cards_svg = "\n".join(
        build_card(repo, pos[0], pos[1]) for repo, pos in zip(filtered, positions)
    )

    svg = f"""<svg width="900" height="460" viewBox="0 0 900 460" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="900" y2="460" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0a1220"/>
      <stop offset="50%" stop-color="#0d1526"/>
      <stop offset="100%" stop-color="#080e1a"/>
    </linearGradient>
    <radialGradient id="glow" cx="25%" cy="15%" r="45%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <rect x="2" y="2" width="896" height="456" rx="16" fill="url(#bgGrad)" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="2" y="2" width="896" height="456" rx="16" fill="url(#glow)"/>

  <text x="28" y="38" fill="#38bdf8" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="14" font-weight="700" letter-spacing="1.5">PROJECTS.LIST</text>
  <text x="175" y="38" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13">./projects.sh --all</text>
  <text x="872" y="38" text-anchor="end" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13">{len(filtered)} projects</text>
  <line x1="28" y1="54" x2="872" y2="54" stroke="#1e293b" stroke-width="1"/>

{cards_svg}
</svg>
"""
    os.makedirs("assets", exist_ok=True)
    with open("assets/projects.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
