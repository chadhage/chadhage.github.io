import html
import os
import re
import sys
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROJECTS_PATH = os.path.join(ROOT, "site", "projects.html")
OWNER = os.environ.get("GITHUB_OWNER", "chadhage")


def github_get(path):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "chadhage-projects-sync",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(f"https://api.github.com{path}", headers=headers)
    with urlopen(request, timeout=30) as response:
        import json

        return json.load(response)


def list_public_repositories():
    repositories = []
    page = 1

    while True:
        query = urlencode({"per_page": 100, "page": page, "type": "owner", "sort": "created", "direction": "desc"})
        page_repositories = github_get(f"/users/{OWNER}/repos?{query}")
        if not page_repositories:
            break

        for repository in page_repositories:
            if (
                repository.get("owner", {}).get("login", "").lower() == OWNER.lower()
                and repository.get("visibility", "public") == "public"
                and not repository.get("private")
            ):
                repositories.append(repository)

        if len(page_repositories) < 100:
            break
        page += 1

    return sorted(repositories, key=lambda repo: repo["created_at"], reverse=True)


def get_pages_url(repository_name):
    try:
        pages = github_get(f"/repos/{OWNER}/{repository_name}/pages")
    except HTTPError as error:
        if error.code in (404, 403):
            return None
        raise

    return pages.get("html_url") or None


def plain_text(value):
    value = re.sub(r"<[^>]+>", "", value)
    return html.unescape(value).strip()


def humanize_repository_name(name):
    overrides = {
        "aks": "AKS",
        "aca": "ACA",
        "ado": "ADO",
        "adx": "ADX",
        "avd": "AVD",
        "azure": "Azure",
        "ci": "CI",
        "entraid": "Entra ID",
        "finops": "FinOps",
        "git": "Git",
        "github": "GitHub",
        "id": "ID",
        "irl": "IRL",
        "mcp": "MCP",
        "poc": "POC",
        "usf": "USF",
        "waf": "WAF",
    }
    parts = re.split(r"[-_]+", name)
    return " ".join(overrides.get(part.lower(), part[:1].upper() + part[1:].lower()) for part in parts)


def format_created_at(created_at):
    timestamp = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return f"Created {timestamp.strftime('%B')} {timestamp.day}, {timestamp.year}"


def get_repository_name(card):
    match = re.search(
        rf"https://github\.com/{re.escape(OWNER)}/([A-Za-z0-9_.-]+)",
        card,
        flags=re.IGNORECASE,
    )
    return match.group(1).lower() if match else None


def get_card_title(card):
    match = re.search(r"<h2[^>]*>(.*?)</h2>", card, flags=re.DOTALL)
    return plain_text(match.group(1)) if match else None


def get_card_description(card):
    paragraphs = re.findall(r"<p(?![^>]*class=\"project-date\")[^>]*>(.*?)</p>", card, flags=re.DOTALL)
    if not paragraphs:
        return None

    description = paragraphs[0].strip()
    for _ in range(3):
        decoded = html.unescape(description)
        if decoded == description:
            break
        description = decoded

    if re.search(r"<[^>]+>", description):
        return description
    return html.escape(description)


def get_card_id(card, repository_name):
    match = re.search(r"aria-labelledby=\"([^\"]+)\"", card)
    if match:
        return match.group(1).removesuffix("-title")
    slug = re.sub(r"[^A-Za-z0-9]+", "-", repository_name).strip("-").lower()
    return slug or "project"


def make_card(repository, existing_card=None):
    repository_name = repository["name"]
    created_at = format_created_at(repository["created_at"])
    pages_url = get_pages_url(repository_name)

    if existing_card:
        card_title = get_card_title(existing_card)
        description = get_card_description(existing_card)
        card_id = get_card_id(existing_card, repository_name)
    else:
        card_title = humanize_repository_name(repository_name)
        description = repository.get("description") or "A public GitHub repository by Chad Hage."
        card_id = re.sub(r"[^A-Za-z0-9]+", "-", repository_name).strip("-").lower() or "project"
        description = html.escape(description)

    card_title = card_title or humanize_repository_name(repository_name)
    if not description:
        description = "A public GitHub repository by Chad Hage."

    aria_title = html.escape(card_title, quote=True)
    repository_url = f"https://github.com/{OWNER}/{repository_name}"

    links = []
    if pages_url:
        links.append(
            f'            <a href="{html.escape(pages_url, quote=True)}" '
            f'aria-label="{aria_title}: GitHub Pages">GitHub Pages</a>'
        )
    else:
        links.append('            <span class="unpublished">GitHub Pages not published</span>')
    links.append(
        f'            <a href="{repository_url}" '
        f'aria-label="{aria_title}: GitHub repository">Repository</a>'
    )

    return (
        f'        <article class="project" aria-labelledby="{card_id}-title">\n'
        f'          <h2 id="{card_id}-title">{html.escape(card_title)}</h2>\n'
        f'          <p class="project-date">{html.escape(created_at)}</p>\n'
        f"          <p>{description}</p>\n"
        "          <div class=\"project-links\">\n"
        + "\n".join(links)
        + "\n          </div>\n"
        "        </article>"
    )


def main():
    with open(PROJECTS_PATH, "r", encoding="utf-8") as file:
        source = file.read()

    existing_cards = re.findall(
        r'<article class="project"[^>]*>.*?</article>',
        source,
        flags=re.DOTALL,
    )
    existing_by_name = {
        name: card
        for card in existing_cards
        if (name := get_repository_name(card))
    }

    repositories = list_public_repositories()
    cards = []
    included_names = set()

    for repository in repositories:
        repository_name = repository["name"].lower()
        included_names.add(repository_name)
        cards.append(make_card(repository, existing_by_name.get(repository_name)))

    gallery = "\n".join(cards)
    updated = re.sub(
        r'      <div class="gallery">.*?      </div>\n    </main>',
        f'      <div class="gallery">\n{gallery}\n      </div>\n    </main>',
        source,
        count=1,
        flags=re.DOTALL,
    )

    if updated == source:
        print("Projects gallery is already in sync.")
        return 0

    with open(PROJECTS_PATH, "w", encoding="utf-8") as file:
        file.write(updated)

    print(f"Synced {len(included_names)} public repositories.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
