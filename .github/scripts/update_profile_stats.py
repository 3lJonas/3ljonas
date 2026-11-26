"""Build the profile card from GitHub's public repository metadata."""

import json
import os
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


def public_repositories(owner):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-profile-stats",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    page = 1
    while True:
        url = (
            f"https://api.github.com/users/{quote(owner, safe='')}/repos"
            f"?type=owner&per_page=100&page={page}"
        )
        with urlopen(Request(url, headers=headers), timeout=20) as response:
            batch = json.load(response)
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def render_card(repository_count, languages):
    largest_count = max(languages.values(), default=1)
    rows = []
    for index, (language, count) in enumerate(
        sorted(languages.items(), key=lambda item: (-item[1], item[0].casefold()))[:4]
    ):
        y = 79 + index * 28
        bar_width = round(210 * count / largest_count)
        rows.append(
            f'    <text x="407" y="{y + 5}" fill="#e5f4f6">{escape(language)}</text>\n'
            f'    <rect x="583" y="{y - 4}" width="210" height="8" rx="4" fill="#294552"/>\n'
            f'    <rect x="583" y="{y - 4}" width="{bar_width}" height="8" rx="4" fill="#67e1c4"/>\n'
            f'    <text x="855" y="{y + 5}" fill="#b9cdd7" text-anchor="end">{count}</text>'
        )
    if not rows:
        rows.append('    <text x="407" y="84" fill="#b9cdd7">Sin datos de lenguajes</text>')

    chart = "\n".join(rows)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="920" height="208" viewBox="0 0 920 208" role="img" aria-labelledby="title desc">
  <title id="title">Estadísticas públicas de GitHub</title>
  <desc id="desc">{repository_count} repositorios públicos. {len(languages)} lenguajes principales en repositorios propios no archivados, excluido el repositorio del perfil.</desc>
  <rect x="1" y="1" width="918" height="206" rx="22" fill="#102633" stroke="#3b5967" stroke-width="2"/>
  <path d="M365 31v146" stroke="#3b5967"/>
  <g font-family="system-ui, -apple-system, Segoe UI, sans-serif">
    <text x="42" y="50" fill="#97f0de" font-size="16" font-weight="650">Repositorios públicos</text>
    <text x="40" y="132" fill="#f2fafc" font-size="74" font-weight="750">{repository_count}</text>
    <text x="44" y="170" fill="#b9cdd7" font-size="17">{len(languages)} lenguajes principales</text>
    <text x="407" y="50" fill="#97f0de" font-size="16" font-weight="650">Lenguaje principal por repositorio</text>
  </g>
  <g font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="15">
{chart}
  </g>
  <text x="407" y="189" fill="#b9cdd7" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="11">Repositorios propios no archivados, excluido el perfil</text>
</svg>
"""


def main():
    owner = os.environ.get("GITHUB_REPOSITORY", "3lJonas/3ljonas").split("/", 1)[0]
    repositories = [repo for repo in public_repositories(owner) if not repo["private"]]
    languages = Counter(
        repo["language"]
        for repo in repositories
        if repo["language"]
        and not repo["archived"]
        and not repo["fork"]
        and repo["name"].casefold() != owner.casefold()
    )
    card = Path(__file__).resolve().parents[2] / "assets" / "profile" / "stats.svg"
    card.write_text(render_card(len(repositories), languages), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
