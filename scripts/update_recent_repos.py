import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
START = "<!-- RECENT-REPOS:START -->"
END = "<!-- RECENT-REPOS:END -->"
MAX_REPOS = 6


def fetch_repos(owner, token):
    url = f"https://api.github.com/users/{owner}/repos?per_page=100&type=owner&sort=pushed"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{owner}-profile-readme",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def is_listed(repo, profile_repo):
    if repo["fork"] or repo["archived"]:
        return False
    name = repo["name"]
    if name == profile_repo or "-backup" in name:
        return False
    return True


def format_section(repos):
    lines = [
        "| 仓库 | 语言 | 最近更新 |",
        "| --- | --- | --- |",
    ]
    for r in repos:
        lang = r.get("language") or "—"
        updated = r["pushed_at"][:10]
        lines.append(f"| **[{r['name']}]({r['html_url']})** | {lang} | {updated} |")
    return "\n".join(lines)


def main():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN or GH_TOKEN is required")
    owner, profile_repo = os.environ.get("GITHUB_REPOSITORY", "CozyOct1/CozyOct1").split("/", 1)

    repos = [r for r in fetch_repos(owner, token) if is_listed(r, profile_repo)]
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    section = "\n".join([START, format_section(repos[:MAX_REPOS]), END])

    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if pattern.search(text) is None:
        sys.exit("RECENT-REPOS markers not found in README.md")
    README.write_text(pattern.sub(lambda _: section, text, count=1), encoding="utf-8")


if __name__ == "__main__":
    main()
