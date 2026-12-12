#!/usr/bin/env python3
"""
Generate GitHub repos dashboard for the current repository owner.
Produces README.md, data/dashboard.json (zero-rate-limit web snapshot),
and updates the user's profile README (username/username) when PAT is set.
"""
import base64
import html
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from urllib.parse import quote, urlparse

import requests

OWNER = os.getenv("GITHUB_REPOSITORY_OWNER") or os.getenv("GITHUB_ACTOR") or "unknown"
PERSONAL_TOKEN = os.getenv("PERSONAL_ACCESS_TOKEN")
# Set when a PERSONAL_ACCESS_TOKEN was provided but GitHub rejected it (expired/revoked)
PAT_REJECTED = False
# Prefer personal token so we can read private repos and write to the profile repo
TOKEN = PERSONAL_TOKEN or os.getenv("GITHUB_TOKEN")
REPO_NAME = os.getenv("GITHUB_REPOSITORY", f"{OWNER}/github-repos-dashboard").split("/")[-1]
REQUEST_TIMEOUT = 15

HEADERS = {"Accept": "application/vnd.github+json"}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

CATEGORY_LABELS = {
    "Unity / Game": "🎮 Unity / Game",
    "AI / ML": "🤖 AI / ML",
    "Bot / Mini App": "💬 Bot / Mini App",
    "Web / Frontend": "🌐 Web / Frontend",
    "Other": "📁 Other",
}

# Priority 1: Explicit repository topics
TOPIC_MAP = {
    "unity": "Unity / Game",
    "unity3d": "Unity / Game",
    "game": "Unity / Game",
    "gamedev": "Unity / Game",
    "shader": "Unity / Game",
    "webgl": "Unity / Game",
    "threejs": "Unity / Game",
    "ai": "AI / ML",
    "ml": "AI / ML",
    "machine-learning": "AI / ML",
    "deep-learning": "AI / ML",
    "llm": "AI / ML",
    "gpt": "AI / ML",
    "openai": "AI / ML",
    "bedrock": "AI / ML",
    "nlp": "AI / ML",
    "computer-vision": "AI / ML",
    "data-science": "AI / ML",
    "bot": "Bot / Mini App",
    "zalo": "Bot / Mini App",
    "miniapp": "Bot / Mini App",
    "mini-app": "Bot / Mini App",
    "telegram": "Bot / Mini App",
    "discord": "Bot / Mini App",
    "react": "Web / Frontend",
    "nextjs": "Web / Frontend",
    "vue": "Web / Frontend",
    "svelte": "Web / Frontend",
    "angular": "Web / Frontend",
    "frontend": "Web / Frontend",
    "web": "Web / Frontend",
    "html": "Web / Frontend",
    "css": "Web / Frontend",
}

# Priority 2: Domain keywords on name + description (evaluated BEFORE language fallback)
# Keep identical with index.html so README and Web Dashboard never disagree.
KEYWORD_RULES = [
    (
        "Unity / Game",
        {
            "unity", "unity3d", "game", "gamedev", "shader", "shaderlab",
            "webgl", "threejs", "fps", "dungeon", "survivor", "zombie",
            "platformer", "metroidvania", "urp", "photon",
        },
        ("unity", "shader", "three js", "game", "platformer", "metroidvania", "farming"),
    ),
    (
        "AI / ML",
        {
            "ai", "ml", "llm", "gpt", "openai", "bedrock", "gemini",
            "onnx", "gnn", "opencv", "chatbot", "rag", "agent", "agents", "whisper",
        },
        ("machine learning", "deep learning", "data science", "voice agent", "neural", "bedrock", "openai", "chatbot"),
    ),
    (
        "Bot / Mini App",
        {"zalo", "bot", "miniapp", "telegram", "discord"},
        ("mini app", "miniapp", "zalo"),
    ),
    (
        "Web / Frontend",
        {"react", "nextjs", "vue", "svelte", "angular", "frontend", "html", "css", "tailwind", "dashboard"},
        ("next js", "frontend", "tailwind"),
    ),
]

# Priority 3: Primary language fallback
LANGUAGE_MAP = {
    "c#": "Unity / Game",
    "shaderlab": "Unity / Game",
    "hlsl": "Unity / Game",
    "glsl": "Unity / Game",
    "gdscript": "Unity / Game",
    "python": "AI / ML",
    "jupyter notebook": "AI / ML",
    "html": "Web / Frontend",
    "css": "Web / Frontend",
    "scss": "Web / Frontend",
    "javascript": "Web / Frontend",
    "typescript": "Web / Frontend",
    "vue": "Web / Frontend",
    "svelte": "Web / Frontend",
}

# Dynamic badge metadata for profile README toolchain section (verified Simple Icons slugs)
LANGUAGE_BADGE_META = {
    "c#": ("239120", "dotnet", "white"),
    "python": ("3776AB", "python", "white"),
    "typescript": ("3178C6", "typescript", "white"),
    "javascript": ("F7DF1E", "javascript", "black"),
    "html": ("E34F26", "html5", "white"),
    "css": ("1572B6", "css3", "white"),
    "scss": ("CC6699", "sass", "white"),
    "shaderlab": ("222C37", "unity", "white"),
    "jupyter notebook": ("F37626", "jupyter", "white"),
    "go": ("00ADD8", "go", "white"),
    "rust": ("000000", "rust", "white"),
    "java": ("ED8B00", "openjdk", "white"),
    "c++": ("00599C", "cplusplus", "white"),
    "c": ("A8B9CC", "c", "black"),
    "php": ("777BB4", "php", "white"),
    "ruby": ("CC342D", "ruby", "white"),
    "swift": ("F05138", "swift", "white"),
    "kotlin": ("7F52FF", "kotlin", "white"),
    "dart": ("0175C2", "dart", "white"),
    "shell": ("121011", "gnubash", "white"),
    "dockerfile": ("2496ED", "docker", "white"),
    "vue": ("4FC08D", "vuedotjs", "black"),
    "svelte": ("FF3E00", "svelte", "white"),
    "mathematica": ("DD1100", "wolframmathematica", "white"),
}

# Frameworks / engines / platforms inferred automatically from public repo metadata
TECH_STACK_RULES = [
    ("Unity", {"unity", "unity3d", "shaderlab", "urp", "photon"}, ("unity",), "111827", "unity", "white"),
    ("Three.js", {"threejs"}, ("three js", "three.js"), "000000", "threedotjs", "white"),
    ("WebGL", {"webgl"}, ("webgl",), "990000", "webgl", "white"),
    ("AWS Bedrock", {"bedrock"}, ("amazon bedrock", "aws bedrock"), "FF9900", None, "black"),
    ("Google Gemini", {"gemini"}, ("gemini api", "google gemini"), "8E75B2", "googlegemini", "white"),
    ("LLM & Agents", {"openai", "llm", "gpt", "agent", "agents"}, ("openai", "voice agent"), "412991", None, "white"),
    ("ONNX", {"onnx"}, ("onnx",), "005CED", "onnx", "white"),
    ("OpenCV", {"opencv"}, ("opencv",), "5C3EE8", "opencv", "white"),
    ("Selenium", {"selenium"}, ("selenium",), "43B02A", "selenium", "white"),
    ("React", {"react"}, ("react",), "20232A", "react", "61DAFB"),
    ("Next.js", {"nextjs"}, ("next js", "next.js"), "000000", "nextdotjs", "white"),
    ("Docker", {"docker", "dockerfile"}, ("docker",), "2496ED", "docker", "white"),
    ("PyTorch", {"pytorch"}, ("pytorch",), "EE4C2C", "pytorch", "white"),
    ("FastAPI", {"fastapi"}, ("fastapi",), "009688", "fastapi", "white"),
    ("Chrome Extensions", {"chrome", "extension"}, ("chrome extension", "chrome/edge extension"), "4285F4", "googlechrome", "white"),
    ("Zalo Mini App", {"zalo", "miniapp"}, ("zalo", "mini app"), "0068FF", None, "white"),
]


def _clean_description(desc) -> str:
    cleaned = " ".join((desc or "").split())
    return cleaned or "-"


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:-—|/")
    return (cut or text[: limit - 1]) + "…"


def sanitize_private_repo(repo: dict) -> dict:
    """Keep ONLY name and description (tác dụng) for private repositories."""
    return {
        "name": (repo.get("name") or "-").strip() or "-",
        "description": _clean_description(repo.get("description")),
    }


def sanitize_public_repo(repo: dict) -> dict:
    """Keep public fields required by the web dashboard snapshot."""
    return {
        "name": repo.get("name") or "-",
        "html_url": repo.get("html_url") or "",
        "homepage": _safe_http_url(repo.get("homepage")),
        "description": _clean_description(repo.get("description")),
        "language": repo.get("language"),
        "topics": list(repo.get("topics") or []),
        "updated_at": repo.get("updated_at") or "",
        "stargazers_count": repo.get("stargazers_count", 0),
        "forks_count": repo.get("forks_count", 0),
        "open_issues_count": repo.get("open_issues_count", 0),
        "private": False,
        "is_template": bool(repo.get("is_template")),
        "pinned": bool(repo.get("pinned")),
        "category": categorize_key(repo),
    }


def sanitize_profile(profile: dict | None, username: str, public_count: int) -> dict:
    data = profile or {}
    return {
        "login": data.get("login") or username,
        "name": data.get("name"),
        "avatar_url": data.get("avatar_url") or "",
        "bio": data.get("bio"),
        "created_at": data.get("created_at"),
        "public_repos": data.get("public_repos", public_count),
        "followers": data.get("followers", 0),
        "following": data.get("following", 0),
        "company": data.get("company"),
        "location": data.get("location"),
        "blog": data.get("blog") or "",
        "twitter_username": data.get("twitter_username"),
        "html_url": data.get("html_url") or f"https://github.com/{username}",
    }


def split_repos(repos):
    public_repos = [r for r in repos if not r.get("private")]
    private_repos = sorted(
        (sanitize_private_repo(r) for r in repos if r.get("private")),
        key=lambda r: r["name"].lower(),
    )
    return public_repos, private_repos


def resolve_auth_headers():
    """Validate PERSONAL_ACCESS_TOKEN; fall back to GITHUB_TOKEN on 401 so public sync never aborts."""
    global PERSONAL_TOKEN, PAT_REJECTED
    if not PERSONAL_TOKEN:
        return
    try:
        resp = requests.get("https://api.github.com/user", headers=HEADERS, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        print(f"Could not validate PERSONAL_ACCESS_TOKEN ({exc}); keeping current headers")
        return
    if resp.status_code == 401:
        print("PERSONAL_ACCESS_TOKEN expired/invalid (401); falling back to GITHUB_TOKEN (preserving cached private repo list if present)")
        print(
            "::error title=PERSONAL_ACCESS_TOKEN expired::GitHub rejected PERSONAL_ACCESS_TOKEN (401). "
            "Private repo count is frozen at the cached list and the profile README will NOT be updated. "
            "Create a new Classic PAT (repo scope) and update the repository secret PERSONAL_ACCESS_TOKEN."
        )
        PERSONAL_TOKEN = None
        PAT_REJECTED = True
        fallback_token = os.getenv("GITHUB_TOKEN")
        if fallback_token:
            HEADERS["Authorization"] = f"Bearer {fallback_token}"
        else:
            HEADERS.pop("Authorization", None)


def load_cached_private_repos(owner: str, snapshot_path: str = "data/dashboard.json") -> list[dict]:
    if not os.path.exists(snapshot_path):
        return []
    try:
        with open(snapshot_path, encoding="utf-8") as f:
            snapshot = json.load(f)
    except (OSError, ValueError):
        return []
    snap_owner = (snapshot.get("owner") or "").strip().lower()
    if snap_owner and snap_owner != owner.strip().lower():
        return []
    cached = []
    for item in snapshot.get("private_repos") or []:
        if not isinstance(item, dict) or not item.get("name"):
            continue
        cached.append({
            "name": str(item["name"]),
            "description": item.get("description") or "-",
            "private": True,
        })
    return cached


def _get_authenticated_login():
    if not PERSONAL_TOKEN:
        return None
    resp = requests.get("https://api.github.com/user", headers=HEADERS, timeout=REQUEST_TIMEOUT)
    if resp.status_code == 200:
        return (resp.json().get("login") or "").strip()
    print(f"Authenticated user check failed ({resp.status_code}), falling back to public repos")
    return None


def get_profile(username: str):
    resp = requests.get(
        f"https://api.github.com/users/{username}",
        headers=HEADERS,
        timeout=REQUEST_TIMEOUT,
    )
    if resp.status_code == 200:
        return resp.json()
    print(f"Error fetching profile for {username}: {resp.status_code}")
    return None


def _fetch_repo_pages(url: str, base_params: dict, owner_filter: str | None = None):
    repos = []
    for page in range(1, 11):
        params = {**base_params, "page": page}
        resp = requests.get(url, headers=HEADERS, params=params, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            print(f"Error fetching repos from {url}: {resp.status_code}")
            return None if page == 1 else repos
        data = resp.json()
        if not data:
            break
        raw_count = len(data)
        if owner_filter:
            data = [
                r for r in data
                if (r.get("owner", {}).get("login") or "").lower() == owner_filter
            ]
        repos.extend(data)
        if raw_count < base_params.get("per_page", 100):
            break
    return repos


def get_repos(username: str):
    auth_login = _get_authenticated_login()
    if auth_login and auth_login.lower() == username.lower():
        repos = _fetch_repo_pages(
            "https://api.github.com/user/repos",
            {"per_page": 100, "sort": "updated", "affiliation": "owner"},
            owner_filter=username.lower(),
        )
        if repos is not None:
            return repos
        print("Falling back to /users/{username}/repos")

    repos = _fetch_repo_pages(
        f"https://api.github.com/users/{username}/repos",
        {"per_page": 100, "sort": "updated", "type": "owner"},
    )
    if repos is None:
        raise RuntimeError(f"Failed to fetch repositories for {username}")
    return repos


def categorize_key(repo: dict) -> str:
    topics = [t.lower() for t in (repo.get("topics") or [])]
    for topic in topics:
        if topic in TOPIC_MAP:
            return TOPIC_MAP[topic]

    raw_text = f"{repo.get('name') or ''} {repo.get('description') or ''}"
    normalized = re.sub(r"[^a-z0-9]+", " ", raw_text.lower()).strip()
    tokens = set(normalized.split()) if normalized else set()

    for category, rule_tokens, rule_phrases in KEYWORD_RULES:
        if tokens & rule_tokens:
            return category
        if any(phrase in normalized for phrase in rule_phrases):
            return category

    lang = (repo.get("language") or "").lower()
    if lang in LANGUAGE_MAP:
        return LANGUAGE_MAP[lang]

    return "Other"


def categorize(repo: dict) -> str:
    return CATEGORY_LABELS[categorize_key(repo)]


def _safe_http_url(url: str | None) -> str:
    if not url:
        return ""
    candidate = url.strip()
    if not candidate or " " in candidate:
        return ""
    if "://" not in candidate:
        if ":" in candidate.split("/")[0]:
            return ""
        candidate = f"https://{candidate}"
    parsed = urlparse(candidate)
    if parsed.scheme in ("http", "https") and parsed.netloc:
        return candidate
    return ""


def _shields_escape(text: str) -> str:
    return quote(text.replace("-", "--").replace("_", "__"), safe="")


def _build_badge(label: str, color: str, logo: str | None = None, logo_color: str = "white") -> str:
    encoded = _shields_escape(label)
    params = ["style=for-the-badge"]
    if logo:
        params.append(f"logo={logo}")
        params.append(f"logoColor={logo_color}")
    return f"![{label}](https://img.shields.io/badge/{encoded}-{color}?{'&'.join(params)})"


def build_language_badge(lang: str) -> str:
    meta = LANGUAGE_BADGE_META.get(lang.lower())
    if meta:
        color, logo, logo_color = meta
        return _build_badge(lang, color, logo, logo_color)
    return _build_badge(lang, "4B5563")


def build_toolchain_badges(public_repos, limit: int = 8) -> list[str]:
    counts = Counter(r.get("language") for r in public_repos if r.get("language"))
    if not counts:
        return ["_No languages detected yet._"]
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0].lower()))[:limit]
    return [build_language_badge(lang) for lang, _ in ranked]


def detect_tech_stack_badges(public_repos, limit: int = 10) -> list[str]:
    hits = Counter()
    for repo in public_repos:
        raw = " ".join([
            repo.get("name") or "",
            repo.get("description") or "",
            repo.get("language") or "",
            " ".join(repo.get("topics") or []),
        ])
        normalized = re.sub(r"[^a-z0-9]+", " ", raw.lower()).strip()
        tokens = set(normalized.split()) if normalized else set()
        for label, rule_tokens, rule_phrases, *_ in TECH_STACK_RULES:
            if (tokens & rule_tokens) or any(p in normalized for p in rule_phrases):
                hits[label] += 1

    if not hits:
        return []

    rule_by_label = {r[0]: r for r in TECH_STACK_RULES}
    ranked = sorted(hits.items(), key=lambda item: (-item[1], item[0].lower()))[:limit]
    badges = []
    for label, _ in ranked:
        _, _, _, color, logo, logo_color = rule_by_label[label]
        badges.append(_build_badge(label, color, logo, logo_color))
    return badges


def _render_progress_bar(count: int, total: int, width: int = 12) -> str:
    if total <= 0:
        return "░" * width
    filled = round((count / total) * width)
    filled = max(1 if count > 0 else 0, min(width, filled))
    return ("█" * filled) + ("░" * (width - filled))


def get_pinned_repo_names(username: str, public_repos: list[dict]) -> list[str]:
    """Resolve pinned public repo names from PINNED_REPOS env and GitHub GraphQL pinnedItems."""
    canonical_by_lower = {
        (r.get("name") or "").lower(): r.get("name")
        for r in public_repos
        if r.get("name")
    }
    raw_candidates = [
        item.strip()
        for item in os.getenv("PINNED_REPOS", "").split(",")
        if item.strip()
    ]

    if TOKEN and username:
        try:
            gql_query = (
                "query($login: String!) { "
                "user(login: $login) { "
                "pinnedItems(first: 6, types: REPOSITORY) { "
                "nodes { ... on Repository { name } } "
                "} } }"
            )
            resp = requests.post(
                "https://api.github.com/graphql",
                headers=HEADERS,
                json={"query": gql_query, "variables": {"login": username}},
                timeout=REQUEST_TIMEOUT,
            )
            if resp.status_code == 200:
                nodes = (
                    resp.json()
                    .get("data", {})
                    .get("user", {})
                    .get("pinnedItems", {})
                    .get("nodes", [])
                )
                for node in nodes or []:
                    if isinstance(node, dict) and node.get("name"):
                        raw_candidates.append(node["name"].strip())
        except Exception:
            pass

    resolved = []
    seen = set()
    for name in raw_candidates:
        key = name.lower()
        canonical = canonical_by_lower.get(key)
        if canonical and key not in seen:
            seen.add(key)
            resolved.append(canonical)
    return resolved


def _select_featured_repos(public_repos, owner: str, limit: int = 10, pinned_names=None):
    by_lower = {
        (r.get("name") or "").lower(): r
        for r in public_repos
        if r.get("name")
    }
    pinned = []
    pinned_keys = set()
    for name in pinned_names or []:
        key = (name or "").lower()
        repo = by_lower.get(key)
        if repo and key != owner.lower() and key not in pinned_keys:
            pinned_keys.add(key)
            pinned.append(repo)

    candidates = [
        r for r in public_repos
        if (r.get("name") or "").lower() != owner.lower()
        and (r.get("name") or "").lower() not in pinned_keys
    ]
    # Prioritize repos with a meaningful description so every showcase row tells a clear story
    with_desc = [r for r in candidates if _clean_description(r.get("description")) != "-"]
    without_desc = [r for r in candidates if _clean_description(r.get("description")) == "-"]
    with_desc.sort(key=lambda r: (r.get("updated_at") or "", r.get("stargazers_count", 0)), reverse=True)
    without_desc.sort(key=lambda r: (r.get("stargazers_count", 0), r.get("updated_at") or ""), reverse=True)
    return (pinned + with_desc + without_desc)[:limit]


def _adaptive_picture(dark_src: str, light_src: str, alt: str, height: int | None = None) -> str:
    height_attr = f' height="{height}"' if height else ""
    return (
        "<picture>"
        f'<source media="(prefers-color-scheme: dark)" srcset="{dark_src}">'
        f'<source media="(prefers-color-scheme: light)" srcset="{light_src}">'
        f'<img alt="{alt}" src="{light_src}"{height_attr}>'
        "</picture>"
    )


def _url_exists(url: str) -> bool:
    try:
        resp = requests.head(url, timeout=5, allow_redirects=True)
        return resp.status_code == 200
    except requests.RequestException:
        return False


def _resolve_snake_urls(owner: str, include_snake: bool | None = None):
    snake_dark = f"https://raw.githubusercontent.com/{owner}/{owner}/output/github-contribution-grid-snake-dark.svg"
    snake_light = f"https://raw.githubusercontent.com/{owner}/{owner}/output/github-contribution-grid-snake.svg"
    if include_snake is False:
        return None
    if include_snake is True:
        return (snake_dark, snake_light)
    has_light = _url_exists(snake_light)
    has_dark = _url_exists(snake_dark)
    if not has_light and not has_dark:
        return None
    return (
        snake_dark if has_dark else snake_light,
        snake_light if has_light else snake_dark,
    )


def _mermaid_escape(text: str) -> str:
    cleaned = " ".join((text or "").split())
    cleaned = re.sub(r'["`<>[\](){};]', " ", cleaned)
    cleaned = " ".join(cleaned.split())
    return cleaned or "-"


def build_profile_mermaid(display_name: str, public_repos: list[dict], private_count: int, owner: str) -> list[str]:
    candidates = [
        r for r in public_repos
        if (r.get("name") or "").lower() != owner.lower()
    ]
    if not candidates:
        return []

    by_category = defaultdict(list)
    for repo in candidates:
        by_category[categorize_key(repo)].append(repo)

    non_other = [
        (cat_key, items) for cat_key, items in by_category.items()
        if cat_key != "Other"
    ]
    selected_categories = (
        sorted(non_other, key=lambda item: (-len(item[1]), item[0]))
        if non_other
        else sorted(by_category.items(), key=lambda item: (-len(item[1]), item[0]))
    )[:4]

    overall_lang_counts = Counter(r.get("language") for r in public_repos if r.get("language"))

    summary = (
        f"{len(public_repos)} Public · {private_count} Private"
        if private_count
        else f"{len(public_repos)} Public Repos"
    )

    lines = [
        "```mermaid",
        "flowchart LR",
        f'    DEV(["{_mermaid_escape(display_name)} · {summary}"])',
        '    subgraph DOMAINS["Focus Domains"]',
    ]

    domain_edges = []
    for i, (cat_key, items) in enumerate(selected_categories, start=1):
        lines.append(f'        D{i}["{_mermaid_escape(cat_key)} · {len(items)}"]')
        domain_edges.append(f"    DEV --> D{i}")
    lines.append("    end")

    lang_nodes = {}
    lang_edges = []
    for i, (_, items) in enumerate(selected_categories, start=1):
        cat_langs = Counter(r.get("language") for r in items if r.get("language"))
        if not cat_langs:
            continue
        top_lang = sorted(cat_langs.items(), key=lambda item: (-item[1], item[0].lower()))[0][0]
        if top_lang not in lang_nodes:
            lang_nodes[top_lang] = f"L{len(lang_nodes) + 1}"
        lang_edges.append(f"    D{i} --> {lang_nodes[top_lang]}")

    if lang_nodes:
        lines.append('    subgraph STACK["Top Languages"]')
        for lang, node_id in lang_nodes.items():
            lines.append(f'        {node_id}["{_mermaid_escape(lang)} · {overall_lang_counts[lang]}"]')
        lines.append("    end")

    project_nodes = []
    project_edges = []
    for i, (_, items) in enumerate(selected_categories, start=1):
        featured_list = _select_featured_repos(items, owner, limit=1)
        if not featured_list:
            continue
        repo_name = featured_list[0].get("name") or "-"
        project_nodes.append(f'        P{i}["{_mermaid_escape(repo_name)}"]')
        project_edges.append(f"    D{i} -.-> P{i}")

    if project_nodes:
        lines.append('    subgraph PROJECTS["Latest Highlights"]')
        lines.extend(project_nodes)
        lines.append("    end")

    lines.extend(domain_edges)
    lines.extend(lang_edges)
    lines.extend(project_edges)
    lines.append("```")
    return lines


def generate_profile_readme(repos, profile=None, include_snake: bool | None = None, pinned_names=None):
    now_dt = datetime.now(timezone.utc)
    now = now_dt.strftime("%Y-%m-%d")
    public_repos, private_repos = split_repos(repos)
    total = len(public_repos) + len(private_repos)
    cache_bust = now_dt.strftime("%Y%m%d%H%M")

    prof = sanitize_profile(profile, OWNER, len(public_repos))
    display_name = (prof.get("name") or OWNER).strip()
    raw_bio = " ".join((prof.get("bio") or "").split())
    # Ignore bios that are just a bare URL (e.g. self-link to github.com/<owner>)
    bio = "" if (not raw_bio or re.fullmatch(r"https?://\S+", raw_bio, flags=re.IGNORECASE)) else raw_bio

    cat_counts = Counter(categorize_key(r) for r in public_repos)
    top_domains = [
        cat for cat, _ in sorted(cat_counts.items(), key=lambda x: (-x[1], x[0]))
        if cat != "Other"
    ][:3]
    domain_summary = " · ".join(top_domains) if top_domains else "Software Engineering · Open Source"

    header_subtitle = bio if (bio and len(bio) <= 72) else f"{domain_summary} · Building Real Systems"
    header = (
        "![Header](https://capsule-render.vercel.app/api?type=waving&height=205"
        "&color=0:0f172a,50:1d4ed8,100:6d28d9"
        f"&text={quote(display_name)}&fontColor=ffffff&fontSize=42&fontAlignY=36"
        f"&desc={quote(header_subtitle)}&descAlignY=58&descSize=16&animation=fadeIn)"
    )

    typing_lines = [
        f"Hi, I'm {display_name}",
        domain_summary,
        (
            f"{len(public_repos)} Public & {len(private_repos)} Private Projects"
            if private_repos
            else f"Shipping across {len(public_repos)} Public Repositories"
        ),
        "Open to Collaboration & Interesting Problems",
    ]
    encoded_typing = ";".join(quote(line, safe="") for line in typing_lines)
    typing = (
        f"[![Typing SVG](https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600"
        f"&size=20&duration=2600&pause=900&color=4F46E5&center=true&vCenter=true&repeat=true&width=680"
        f"&lines={encoded_typing})](https://github.com/{OWNER})"
    )

    dashboard_url = f"https://{OWNER.lower()}.github.io/{REPO_NAME}/"
    source_url = f"https://github.com/{OWNER}/{REPO_NAME}"
    workflow_url = f"https://github.com/{OWNER}/{REPO_NAME}/actions/workflows/update-dashboard.yml"
    profile_views = f"https://komarev.com/ghpvc/?username={OWNER}&style=for-the-badge&color=6d28d9&label=VIEWS"

    top_badges = [
        f'<a href="{dashboard_url}"><img alt="Interactive Dashboard" src="https://img.shields.io/badge/Interactive_Dashboard-2563EB?style=for-the-badge&logo=githubpages&logoColor=white"></a>',
    ]
    if os.path.exists("docs/ecosystem-map.html"):
        eco_url = f"{dashboard_url.rstrip('/')}/docs/ecosystem-map.html"
        top_badges.append(
            f'<a href="{eco_url}"><img alt="Ecosystem Map" src="https://img.shields.io/badge/Ecosystem_Map-Archify-0EA5E9?style=for-the-badge&logo=diagramsdotnet&logoColor=white"></a>'
        )
    blog_url = _safe_http_url(prof.get("blog"))
    if blog_url:
        if "itch.io" in blog_url.lower():
            top_badges.append(
                f'<a href="{blog_url}"><img alt="Itch.io" src="https://img.shields.io/badge/Itch.io-FA5C5C?style=for-the-badge&logo=itchdotio&logoColor=white"></a>'
            )
        else:
            top_badges.append(
                f'<a href="{blog_url}"><img alt="Website" src="https://img.shields.io/badge/Website-0F172A?style=for-the-badge&logo=googlechrome&logoColor=white"></a>'
            )
    if prof.get("twitter_username"):
        tw = prof["twitter_username"].lstrip("@")
        top_badges.append(
            f'<a href="https://x.com/{quote(tw)}"><img alt="X" src="https://img.shields.io/badge/@{_shields_escape(tw)}-000000?style=for-the-badge&logo=x&logoColor=white"></a>'
        )
    top_badges.append(f'<img alt="Profile Views" src="{profile_views}">')

    meta_parts = []
    if prof.get("location"):
        meta_parts.append(f"📍 {prof['location']}")
    if prof.get("company"):
        meta_parts.append(f"🏢 {prof['company']}")
    repo_meta = (
        f"📦 {total} repos ({len(public_repos)} public · {len(private_repos)} private)"
        if private_repos
        else f"📦 {len(public_repos)} public repos"
    )
    meta_parts.append(repo_meta)
    meta_parts.append(f"🕒 Synced {now}")

    # Self-hosted deterministic Dark & Light SVG cards stored under docs/cards/
    cards_branch = os.getenv("GITHUB_REF_NAME") or "main"
    cards_base_url = f"https://raw.githubusercontent.com/{OWNER}/{REPO_NAME}/{cards_branch}/docs/cards"
    stats_dark = f"{cards_base_url}/stats-dark.svg?v={cache_bust}"
    stats_light = f"{cards_base_url}/stats-light.svg?v={cache_bust}"
    langs_dark = f"{cards_base_url}/langs-dark.svg?v={cache_bust}"
    langs_light = f"{cards_base_url}/langs-light.svg?v={cache_bust}"
    trophies_dark = f"{cards_base_url}/milestones-dark.svg?v={cache_bust}"
    trophies_light = f"{cards_base_url}/milestones-light.svg?v={cache_bust}"
    snake_urls = _resolve_snake_urls(OWNER, include_snake=include_snake)

    language_badges = build_toolchain_badges(public_repos)
    tech_badges = detect_tech_stack_badges(public_repos)
    featured = _select_featured_repos(public_repos, OWNER, limit=10, pinned_names=pinned_names)
    pinned_lookup = {(n or "").lower() for n in (pinned_names or [])}

    lines = [
        '<div align="center">',
        "",
        header,
        "",
        typing,
        "",
        " ".join(top_badges),
        "",
        f"<sub>{' &nbsp;·&nbsp; '.join(meta_parts)}</sub>",
        "",
        "</div>",
        "",
        "---",
        "",
        "### 🧑‍💻 About & Focus",
        "",
    ]

    if bio:
        lines.append(f"> {bio}")
        lines.append("")

    if top_domains:
        focus_items = ", ".join(f"**{CATEGORY_LABELS[c]}** ({cat_counts[c]})" for c in top_domains)
        lines.append(
            f"Building software across {focus_items}. Explore the full searchable catalog, charts, and interactive Knowledge Graph on the **[Web Dashboard]({dashboard_url})**."
        )
    else:
        lines.append(
            f"Explore the full searchable catalog, charts, and interactive Knowledge Graph on the **[Web Dashboard]({dashboard_url})**."
        )

    lines.extend([
        "",
        "| Domain | Public Repos | Share |",
        "|--------|-------------:|-------|",
    ])
    public_total = len(public_repos)
    for cat_key, count in sorted(cat_counts.items(), key=lambda x: (-x[1], x[0])):
        pct = round((count / public_total) * 100) if public_total else 0
        bar = _render_progress_bar(count, public_total)
        lines.append(f"| {CATEGORY_LABELS[cat_key]} | **{count}** | `{bar}` {pct}% |")

    mermaid_block = build_profile_mermaid(display_name, public_repos, len(private_repos), OWNER)
    if mermaid_block:
        lines.extend([
            "",
            "### 🗺️ Ecosystem Map",
            "",
            *mermaid_block,
        ])

    lines.extend([
        "",
        "### 🛠️ Tech Stack & Domains",
        "",
        '<div align="center">',
        "",
        "**Languages**",
        "",
        " ".join(language_badges),
        "",
    ])

    if tech_badges:
        lines.extend([
            "**Engines, Frameworks & AI Tools**",
            "",
            " ".join(tech_badges),
            "",
        ])

    lines.extend([
        "</div>",
        "",
        "### 🌟 Featured & Recent Projects",
        "",
    ])
    if featured:
        lines.extend([
            "| Project | Category | Language | Highlights | Updated |",
            "|---------|----------|----------|------------|---------|",
        ])
        for r in featured:
            name = r["name"]
            url = r["html_url"]
            stars = r.get("stargazers_count", 0)
            star_tag = f" ⭐ {stars}" if stars > 0 else ""
            pin_tag = "📌 " if name.lower() in pinned_lookup else ""
            lang = r.get("language") or "-"
            updated = (r.get("updated_at") or "")[:10]
            cat = categorize(r)
            homepage = _safe_http_url(r.get("homepage"))
            desc_budget = 76 if homepage else 90
            desc = _truncate(_clean_description(r.get("description")).replace("|", "/"), desc_budget)
            if homepage:
                desc = f"{desc} · [Live]({homepage})"
            lines.append(f"| {pin_tag}[**{name}**]({url}){star_tag} | {cat} | `{lang}` | {desc} | `{updated}` |")
    else:
        lines.append("_No public repositories yet._")

    lines.extend([
        "",
        f"<sub>👉 <a href=\"{dashboard_url}\">Explore all {len(public_repos)} public repos, charts &amp; interactive Knowledge Graph on the Web Dashboard</a></sub>",
    ])

    if private_repos:
        lines.extend([
            "",
            f"### 🔒 Private Projects ({len(private_repos)})",
            "",
            "| Repo | Purpose |",
            "|------|---------|",
        ])
        for r in private_repos:
            name = r["name"].replace("|", "/")
            desc = r["description"][:200].replace("|", "/")
            lines.append(f"| **{name}** | {desc} |")

    lines.extend([
        "",
        "### 📊 GitHub Analytics",
        "",
        '<p align="center">',
        f'  {_adaptive_picture(stats_dark, stats_light, "GitHub Stats", height=175)}',
        f'  {_adaptive_picture(langs_dark, langs_light, "Top Languages", height=175)}',
        "</p>",
        "",
        '<p align="center">',
        f'  {_adaptive_picture(trophies_dark, trophies_light, "GitHub Trophies")}',
        "</p>",
    ])

    if snake_urls:
        snake_dark, snake_light = snake_urls
        lines.extend([
            "",
            "### 🐍 Contribution Activity",
            "",
            '<div align="center">',
            "",
            _adaptive_picture(snake_dark, snake_light, "Contribution snake"),
            "",
            "</div>",
        ])

    lines.extend([
        "",
        "---",
        "",
        '<div align="center">',
        "",
        f"[![Refresh Profile](https://img.shields.io/badge/Refresh_Profile-16A34A?style=for-the-badge&logo=githubactions&logoColor=white)]({workflow_url})",
        f"[![Dashboard Source](https://img.shields.io/badge/Dashboard_Source-1E293B?style=for-the-badge&logo=github&logoColor=white)]({source_url})",
        "",
        "![Footer](https://capsule-render.vercel.app/api?type=waving&height=95&section=footer&color=0:0f172a,50:1d4ed8,100:6d28d9&animation=fadeIn)",
        "",
        "</div>",
    ])
    return "\n".join(lines)


def _get_profile_repo_default_branch(owner: str) -> str | None:
    url = f"https://api.github.com/repos/{owner}/{owner}"
    resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    if resp.status_code == 404:
        print(
            f"Profile repo {owner}/{owner} not found; create a public repo named '{owner}' to enable profile README sync"
        )
        return None
    if resp.status_code == 200:
        return resp.json().get("default_branch") or "main"
    print(f"Could not read default branch for {owner}/{owner} ({resp.status_code}), falling back to 'main'")
    return "main"


def update_profile_readme(content: str) -> str:
    if not PERSONAL_TOKEN:
        print("No PERSONAL_ACCESS_TOKEN set, skip profile update")
        return "skipped (no PERSONAL_ACCESS_TOKEN)"
    branch = _get_profile_repo_default_branch(OWNER)
    if not branch:
        return f"skipped (profile repo {OWNER}/{OWNER} not found)"

    url = f"https://api.github.com/repos/{OWNER}/{OWNER}/contents/README.md"
    resp = requests.get(url, headers=HEADERS, params={"ref": branch}, timeout=REQUEST_TIMEOUT)
    sha = None
    if resp.status_code == 200:
        sha = resp.json().get("sha")

    payload = {
        "message": "chore: auto-update dynamic profile",
        "content": base64.b64encode(content.encode()).decode(),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha

    put = requests.put(url, headers=HEADERS, json=payload, timeout=REQUEST_TIMEOUT)
    if put.status_code in (200, 201):
        print(f"Profile README updated successfully on branch '{branch}'")
        return f"updated (branch '{branch}')"
    print(f"Profile update failed: {put.status_code} - {put.text[:300]}")
    return f"failed (HTTP {put.status_code})"


def _write_step_summary(owner: str, public_count: int, private_count: int, profile_status: str, pages_url: str):
    summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    lines = [
        f"## Repos Dashboard Sync — `{owner}`",
        "",
    ]
    if PAT_REJECTED:
        lines += [
            "> [!CAUTION]",
            "> `PERSONAL_ACCESS_TOKEN` was rejected by GitHub (expired or revoked). Private repos come from the cached",
            "> snapshot and the profile README was **not** updated. Create a new Classic PAT (`repo` scope) and update the",
            "> repository secret `PERSONAL_ACCESS_TOKEN`, then re-run this workflow.",
            "",
        ]
    lines += [
        f"- **Target account**: `{owner}`",
        f"- **Public repos**: **{public_count}**",
        f"- **Private repos** (name + purpose only): **{private_count}**",
        f"- **Profile README (`{owner}/{owner}`)**: {profile_status}",
        f"- **Web Dashboard**: {pages_url}",
        "",
    ]
    with open(summary_path, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))


def _set_step_output(name: str, value: str):
    output_path = os.getenv("GITHUB_OUTPUT")
    if not output_path:
        return
    with open(output_path, "a", encoding="utf-8") as f:
        f.write(f"{name}={value}\n")


def write_dashboard_json(profile, public_repos, private_repos, output_path: str = "data/dashboard.json", pinned_names=None):
    parent = os.path.dirname(output_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    pinned_list = list(pinned_names or [])
    pinned_lookup = {n.lower() for n in pinned_list}
    sanitized_public = []
    for r in public_repos:
        item = sanitize_public_repo(r)
        item["pinned"] = item["name"].lower() in pinned_lookup
        sanitized_public.append(item)
    payload = {
        "schema_version": 1,
        "owner": OWNER,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pinned_repos": pinned_list,
        "profile": sanitize_profile(profile, OWNER, len(public_repos)),
        "public_repos": sanitized_public,
        "private_repos": [sanitize_private_repo(r) for r in private_repos],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")


def generate_readme(repos, profile=None, pinned_names=None):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    public_repos, private_repos = split_repos(repos)
    private = len(private_repos)
    public = len(public_repos)
    total = private + public

    prof = sanitize_profile(profile, OWNER, public)
    display_name = (prof.get("name") or OWNER).strip()

    token_url = "https://github.com/settings/tokens/new?scopes=repo&description=github-repos-dashboard"
    pages_url = f"https://{OWNER.lower()}.github.io/{REPO_NAME}/"
    profile_view_url = f"https://github.com/{OWNER}/{OWNER}"

    current_repo = next(
        (r for r in repos if (r.get("name") or "").lower() == REPO_NAME.lower()),
        None,
    )
    is_template = bool(current_repo and current_repo.get("is_template"))
    template_desc = quote("Automated GitHub repos dashboard and dynamic profile README", safe="")
    use_repo_url = (
        f"https://github.com/new?template_owner={quote(OWNER, safe='')}"
        f"&template_name={quote(REPO_NAME, safe='')}"
        f"&name={quote(REPO_NAME, safe='')}"
        f"&description={template_desc}&visibility=public"
        if is_template
        else f"https://github.com/{OWNER}/{REPO_NAME}/fork"
    )
    use_repo_cta = (
        f"[Use this template]({use_repo_url}) (or [Fork this repo](https://github.com/{OWNER}/{REPO_NAME}/fork))"
        if is_template
        else f"[Fork this repo]({use_repo_url})"
    )

    cat_counts = Counter(categorize_key(r) for r in public_repos)
    has_ecosystem_map = os.path.exists("docs/ecosystem-map.html")
    has_ecosystem_preview = os.path.exists("docs/ecosystem-map-preview.png")
    ecosystem_url = f"{pages_url.rstrip('/')}/docs/ecosystem-map.html"

    badge_line = (
        f"[![Open Web Dashboard](https://img.shields.io/badge/Open_Web_Dashboard-2563EB?style=for-the-badge&logo=githubpages&logoColor=white)]({pages_url}) "
    )
    if has_ecosystem_map:
        badge_line += (
            f"[![Ecosystem Map Archify](https://img.shields.io/badge/Ecosystem_Map-Archify-0EA5E9?style=for-the-badge&logo=diagramsdotnet&logoColor=white)]({ecosystem_url}) "
        )
    badge_line += (
        f"[![View Profile](https://img.shields.io/badge/Profile_{_shields_escape(OWNER)}-1E293B?style=for-the-badge&logo=github&logoColor=white)]({profile_view_url}) "
        f"[![Use For Your Profile](https://img.shields.io/badge/Use_For_Your_Profile-16A34A?style=for-the-badge&logo=githubactions&logoColor=white)]({use_repo_url})"
    )

    lines = [
        f"# 📊 GitHub Repos Dashboard — {display_name}",
        "",
        "Automated GitHub repository catalog, zero-rate-limit static Web Dashboard (`data/dashboard.json`), minimal private-repo listing (name + purpose only), and adaptive light/dark Profile README sync.",
        "",
        badge_line,
        "",
        f"**Web Dashboard**: [{pages_url}]({pages_url})  ",
    ]
    if has_ecosystem_map:
        lines.append(f"**Ecosystem Architecture Map (Archify)**: [{ecosystem_url}]({ecosystem_url})  ")
    lines.extend([
        f"**Updated**: `{now}`  ",
        f"**Total**: **{total} repos** (`{public}` public · `{private}` private)",
        "",
        "> **Using this for your own GitHub Profile?**",
        f"> 1. {use_repo_cta}",
        "> 2. On **your copy's top bar**, open **Actions** → enable workflows *(already enabled if created from template)*",
        "> 3. *(To sync your GitHub Profile & private repos)* Create public repo `<your-username>/<your-username>`, create a Classic PAT (`repo` scope), and save it in **your repo's Settings → Secrets and variables → Actions** as `PERSONAL_ACCESS_TOKEN`",
        "> 4. On **your repo's top bar**, open **Actions → Update Repos Dashboard → Run workflow** (automatically updates your `README.md`, `data/dashboard.json`, and `<your-username>/<your-username>/README.md`)",
        "",
        "## ✨ Features",
        "",
        "- **Unified Categorization**: `scripts/update_dashboard.py` and `index.html` share identical priority rules (`topics → keyword tokens → language → Other`), keeping `README.md` and Web UI 100% consistent.",
        "- **Zero Rate-Limit Snapshot**: GitHub Actions publishes `data/dashboard.json` alongside `README.md` so visitors load the dashboard without hitting GitHub's 60 req/hr unauthenticated limit.",
        "- **Privacy-Safe Private Repos**: When `PERSONAL_ACCESS_TOKEN` is configured, private repos are fetched via `/user/repos?affiliation=owner` and stripped down to **name and purpose only** — no links, languages, stars, or timestamps.",
        "- **Hardened Web UI & Scoped Pages Deploy**: `index.html` renders strictly with safe DOM APIs (zero `innerHTML` / inline handlers) and `pages.yml` deploys `_site/` (`index.html`, `data/dashboard.json`, and `docs/ecosystem-map.html`).",
        "- **Adaptive Profile README**: Automatically syncs `{owner}/{owner}/README.md` (auto-detecting `main`/`master` default branch) with light/dark `<picture>` cards, dynamic language & tech-stack badges, project highlights, and auto-detected contribution snake.",
    ])
    if has_ecosystem_map:
        lines.append(
            "- **Interactive Ecosystem Map (Archify)**: Standalone showcase architecture diagram (`docs/ecosystem-map.html`) mapping the sync pipeline, web workbenches, and core repository clusters."
        )
    lines.append("")
    if has_ecosystem_map and has_ecosystem_preview:
        lines.extend([
            "## 🗺️ Ecosystem Architecture Map (Archify)",
            "",
            f"<sub>Interactive standalone Archify diagram ([Mở sơ đồ tương tác tại đây]({ecosystem_url})):</sub>",
            "",
            f"[![HTL2910 GitHub Ecosystem Architecture](docs/ecosystem-map-preview.png)]({ecosystem_url})",
            "",
        ])

    public_by_lower = {
        (r.get("name") or "").lower(): r
        for r in public_repos
        if r.get("name")
    }
    pinned_repos = []
    seen_pinned = set()
    for name in pinned_names or []:
        key = (name or "").lower()
        repo = public_by_lower.get(key)
        if repo and key not in seen_pinned:
            seen_pinned.add(key)
            pinned_repos.append(repo)

    if pinned_repos:
        lines.extend([
            f"## 📌 Pinned Repositories ({len(pinned_repos)})",
            "",
            "| Repo | Category | Language | Description | Live |",
            "|------|----------|----------|-------------|------|",
        ])
        for r in pinned_repos:
            name = r["name"]
            url = r["html_url"]
            cat = categorize(r)
            lang = r.get("language") or "-"
            desc = _truncate(_clean_description(r.get("description")).replace("|", "/"), 88)
            homepage = _safe_http_url(r.get("homepage"))
            live_cell = f"[Live]({homepage})" if homepage else "-"
            lines.append(f"| 📌 [**{name}**]({url}) | {cat} | `{lang}` | {desc} | {live_cell} |")
        lines.append("")

    lines.extend([
        "## 📈 Domain Breakdown (Public Repos)",
        "",
        "| Domain | Public Repos | Share |",
        "|--------|-------------:|-------|",
    ])

    for cat_key, count in sorted(cat_counts.items(), key=lambda x: (-x[1], x[0])):
        pct = round((count / public) * 100) if public else 0
        bar = _render_progress_bar(count, public)
        lines.append(f"| {CATEGORY_LABELS[cat_key]} | **{count}** | `{bar}` {pct}% |")

    lines.append("")

    if private_repos:
        lines.append(f"## 🔒 Private Repos ({len(private_repos)})")
        lines.append("")
        lines.append("| Repo | Purpose |")
        lines.append("|------|---------|")
        for r in private_repos:
            name = r["name"].replace("|", "/")
            desc = r["description"][:200].replace("|", "/")
            lines.append(f"| **{name}** | {desc} |")
        lines.append("")

    groups = defaultdict(list)
    for r in public_repos:
        groups[categorize(r)].append(r)

    for cat, items in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        lines.append(f"## {cat} ({len(items)})")
        lines.append("")
        lines.append("| Repo | Language | Updated | Stars | Description |")
        lines.append("|------|----------|---------|------:|-------------|")
        for r in sorted(items, key=lambda x: x.get("updated_at") or "", reverse=True)[:30]:
            name = r["name"]
            lang = r.get("language") or "-"
            updated = (r.get("updated_at") or "")[:10]
            stars = r.get("stargazers_count", 0)
            desc = _truncate(_clean_description(r.get("description")).replace("|", "/"), 88)
            url = r["html_url"]
            lines.append(f"| [**{name}**]({url}) | `{lang}` | `{updated}` | {stars} | {desc} |")
        lines.append("")

    lines.extend([
        "---",
        "",
        "<a id=\"setup-guide\"></a>",
        "<details>",
        "<summary><strong>🚀 Detailed Setup Guide (for forked users)</strong></summary>",
        "",
        "> **Note for forked users**: Always use the **Actions** and **Settings** tabs at the top of **your own fork** (never click links inside someone else's repo before running your own workflow). Running **Update Repos Dashboard** on your fork uses `${{ github.repository_owner }}`, so it automatically targets your account (`<your-username>`) and never the upstream repository.",
        "",
        "### 1. Enable GitHub Actions on your fork",
        "",
        "1. On **your fork's top bar**, open the **Actions** tab and click **I understand my workflows, go ahead and enable them**",
        "2. Confirm **Update Repos Dashboard** ([.github/workflows/update-dashboard.yml](.github/workflows/update-dashboard.yml)) is enabled in the left sidebar",
        "",
        "### 2. Enable GitHub Pages (before first run)",
        "",
        "1. On **your fork's top bar**, open **Settings → Pages** and under **Build and deployment**, select Source: **GitHub Actions**",
        "2. The `Deploy to GitHub Pages` workflow packages only `index.html` and `data/dashboard.json` into `_site/` (never exposing `scripts/` or `README.md`)",
        "",
        "### 3. (Optional) Enable Private Repos & Profile README Sync",
        "",
        "Skip this step if you only want a public repos dashboard. To include private repos (name + purpose only) and auto-update your GitHub profile:",
        "",
        "1. **Create your profile repo** (if you don't have one yet): [![Create Profile Repo](https://img.shields.io/badge/Create_Profile_Repo-purple?style=for-the-badge)](https://github.com/new?description=GitHub%20Profile%20README&visibility=public)",
        "   - Repository name must match **your exact GitHub username** · Visibility: **Public**",
        f"2. **Create a Classic PAT**: [![Get Token](https://img.shields.io/badge/Get_Token-orange?style=for-the-badge)]({token_url})",
        "   - Select **Generate new token (classic)**, check the **`repo`** scope, and copy the token",
        "3. **Save it as a repo secret**: on **your fork's top bar**, open **Settings → Secrets and variables → Actions → New repository secret**",
        "   - Name: `PERSONAL_ACCESS_TOKEN` · Value: paste your token",
        "",
        "### 4. Run the dashboard workflow on your fork",
        "",
        "1. On **your fork's top bar**, open **Actions → Update Repos Dashboard → Run workflow**",
        "2. Because the workflow reads `${{ github.repository_owner }}`, it automatically updates **your** `README.md`, `data/dashboard.json`, and `<your-username>/<your-username>/README.md` (auto-detecting `main`/`master`), then triggers GitHub Pages deployment.",
        "",
        "### 5. (Optional) Add Contribution Snake",
        "",
        "The snake section is **automatically hidden** on your profile until the `output` branch exists (no broken image if skipped). To enable it:",
        "",
        "1. In your profile repo (`<your-username>/<your-username>`), create `.github/workflows/snake.yml`:",
        "",
        "```yaml",
        "name: Generate Snake",
        "on:",
        "  schedule:",
        "    - cron: \"0 0 * * *\"",
        "  workflow_dispatch:",
        "jobs:",
        "  generate:",
        "    runs-on: ubuntu-latest",
        "    steps:",
        "      - uses: Platane/snk@v3",
        "        with:",
        "          github_user_name: ${{ github.repository_owner }}",
        "          outputs: |",
        "            dist/github-contribution-grid-snake.svg",
        "            dist/github-contribution-grid-snake-dark.svg?palette=github-dark",
        "      - uses: crazy-max/ghaction-github-pages@v4",
        "        with:",
        "          target_branch: output",
        "          build_dir: dist",
        "        env:",
        "          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}",
        "```",
        "",
        "2. In your profile repo's **Actions** tab → run **Generate Snake**, then re-run **Update Repos Dashboard** on your fork.",
        "",
        "</details>",
        "",
        "*Generated automatically by `scripts/update_dashboard.py`. Run the workflow to refresh.*",
    ])
    return "\n".join(lines)


LANG_CARD_COLORS = {
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Python": "#3572A5",
    "C#": "#178600",
    "C++": "#f34b7d",
    "C": "#555555",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "ShaderLab": "#222c37",
    "Jupyter Notebook": "#DA5B0B",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "Java": "#b07219",
    "Kotlin": "#A97BFF",
    "Shell": "#89e051",
    "Vue": "#41b883",
    "Mathematica": "#dd1100",
}

SVG_CARD_THEMES = {
    "dark": {
        "bg": "#0d1117",
        "surface": "#161b22",
        "border": "#30363d",
        "title": "#38bdf8",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "track": "#21262d",
        "accent": "#34d399",
        "pill_bg": "#1e293b",
    },
    "light": {
        "bg": "#ffffff",
        "surface": "#f6f8fa",
        "border": "#d0d7de",
        "title": "#1d4ed8",
        "text": "#1f2328",
        "muted": "#656d76",
        "track": "#eaeef2",
        "accent": "#059669",
        "pill_bg": "#eef2ff",
    },
}


def _svg_escape(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _render_stats_card_svg(display_name, metrics, theme_name):
    t = SVG_CARD_THEMES[theme_name]
    w, h = 436, 188
    pct_orig = metrics["orig_pct"]
    radius = 30
    circumference = round(2 * math.pi * radius, 2)
    dash_filled = round(circumference * (pct_orig / 100.0), 2)

    rows = [
        ("Repositories", f"{metrics['total_repos']} ({metrics['public_count']} pub · {metrics['private_count']} priv)"),
        ("Original Code", f"{metrics['orig_count']} / {metrics['public_count']} ({pct_orig}%)"),
        ("Stars & Forks", f"{metrics['total_stars']} ★  ·  {metrics['total_forks']} forks"),
        ("Active (≤90d)", f"{metrics['active_90d']} repositories"),
        ("Followers", f"{metrics['followers']} followers · {metrics['following']} following"),
    ]
    rows_svg = []
    for idx, (lbl, val) in enumerate(rows):
        y = 58 + idx * 24
        rows_svg.append(
            f'<text x="20" y="{y}" font-size="12" font-weight="600" fill="{t["muted"]}">{_svg_escape(lbl)}</text>'
            f'<text x="122" y="{y}" font-size="12.5" font-weight="600" fill="{t["text"]}">{_svg_escape(val)}</text>'
        )

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Stats">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>',
        f'  <text x="20" y="30" font-size="15" font-weight="700" font-family="Segoe UI, Ubuntu, sans-serif" fill="{t["title"]}">{_svg_escape(display_name)} · GitHub Stats</text>',
        f'  <g font-family="Segoe UI, Ubuntu, sans-serif">{"".join(rows_svg)}</g>',
        f'  <g transform="translate(366, 102)">',
        f'    <circle r="{radius}" fill="none" stroke="{t["track"]}" stroke-width="7"/>',
        f'    <circle r="{radius}" fill="none" stroke="{t["accent"]}" stroke-width="7" stroke-linecap="round" '
        f'stroke-dasharray="{dash_filled} {circumference}" transform="rotate(-90)"/>',
        f'    <text x="0" y="-2" text-anchor="middle" font-size="15" font-weight="700" font-family="Segoe UI, Ubuntu, sans-serif" fill="{t["text"]}">{pct_orig}%</text>',
        f'    <text x="0" y="14" text-anchor="middle" font-size="9.5" font-weight="600" font-family="Segoe UI, Ubuntu, sans-serif" fill="{t["muted"]}">ORIGINAL</text>',
        f'  </g>',
        '</svg>',
    ])


def _render_langs_card_svg(lang_entries, total_tagged, theme_name):
    t = SVG_CARD_THEMES[theme_name]
    w, h = 436, 188
    bar_x, bar_y, bar_w, bar_h = 20, 48, 396, 10

    bar_parts = [f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{t["track"]}"/>']
    if total_tagged > 0 and lang_entries:
        cur_x = float(bar_x)
        top_items = lang_entries[:6]
        shown_sum = sum(c for _, c in top_items)
        other_cnt = max(0, total_tagged - shown_sum)
        segments = list(top_items) + ([("Other", other_cnt)] if other_cnt > 0 else [])
        for idx, (name, cnt) in enumerate(segments):
            seg_w = (bar_w - (cur_x - bar_x)) if idx == len(segments) - 1 else round((cnt / total_tagged) * bar_w, 2)
            if seg_w <= 0:
                continue
            color = LANG_CARD_COLORS.get(name, "#8b949e")
            clip_rx = ' rx="5"' if len(segments) == 1 else ""
            bar_parts.append(
                f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}"{clip_rx} fill="{color}"/>'
            )
            cur_x += seg_w

    legend_svg = []
    if not lang_entries:
        legend_svg.append(
            f'<text x="20" y="95" font-size="12.5" fill="{t["muted"]}">No language metadata available yet.</text>'
        )
    else:
        for idx, (name, cnt) in enumerate(lang_entries[:6]):
            col = idx % 2
            row = idx // 2
            lx = 20 + col * 202
            ly = 84 + row * 32
            pct = round((cnt / total_tagged) * 100) if total_tagged else 0
            color = LANG_CARD_COLORS.get(name, "#38bdf8")
            short_name = (name[:15] + "…") if len(name) > 16 else name
            legend_svg.append(
                f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
                f'<text x="{lx + 16}" y="{ly}" font-size="12" font-weight="600" fill="{t["text"]}">{_svg_escape(short_name)}</text>'
                f'<text x="{lx + 190}" y="{ly}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{t["muted"]}">{cnt} ({pct}%)</text>'
            )

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top Languages">',
        f'  <defs><clipPath id="barClip_{theme_name}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/></clipPath></defs>',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>',
        f'  <text x="20" y="30" font-size="15" font-weight="700" font-family="Segoe UI, Ubuntu, sans-serif" fill="{t["title"]}">Most Used Languages</text>',
        f'  <g clip-path="url(#barClip_{theme_name})">{"".join(bar_parts)}</g>',
        f'  <g font-family="Segoe UI, Ubuntu, sans-serif">{"".join(legend_svg)}</g>',
        '</svg>',
    ])


def _render_milestones_svg(cards_data, theme_name):
    t = SVG_CARD_THEMES[theme_name]
    w, h = 884, 118
    card_w, card_h, gap, start_x, start_y = 164, 92, 11, 10, 13
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Developer Milestones">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>',
    ]
    for idx, item in enumerate(cards_data[:5]):
        cx = start_x + idx * (card_w + gap)
        parts.append(
            f'  <rect x="{cx}" y="{start_y}" width="{card_w}" height="{card_h}" rx="8" fill="{t["surface"]}" stroke="{t["border"]}"/>'
            f'  <rect x="{cx + 12}" y="{start_y + 12}" width="34" height="18" rx="4" fill="{item["color"]}"/>'
            f'  <text x="{cx + 29}" y="{start_y + 24.5}" text-anchor="middle" font-size="10" font-weight="700" font-family="Consolas, monospace" fill="#ffffff">{_svg_escape(item["rank"])}</text>'
            f'  <text x="{cx + 54}" y="{start_y + 25}" font-size="11" font-weight="600" font-family="Segoe UI, Ubuntu, sans-serif" fill="{t["muted"]}">{_svg_escape(item["title"])}</text>'
            f'  <text x="{cx + 12}" y="{start_y + 56}" font-size="16" font-weight="700" font-family="Segoe UI, Ubuntu, sans-serif" fill="{t["text"]}">{_svg_escape(item["value"])}</text>'
            f'  <text x="{cx + 12}" y="{start_y + 76}" font-size="10.5" font-family="Segoe UI, Ubuntu, sans-serif" fill="{t["muted"]}">{_svg_escape(item["sub"])}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def generate_analytics_svgs(profile, public_repos, private_repos, output_dir="docs/cards"):
    os.makedirs(output_dir, exist_ok=True)
    prof = sanitize_profile(profile, OWNER, len(public_repos))
    display_name = (prof.get("name") or OWNER).strip()
    total_repos = len(public_repos) + len(private_repos)
    orig_count = sum(1 for r in public_repos if not r.get("fork"))
    orig_pct = round((orig_count / len(public_repos)) * 100) if public_repos else 0
    total_stars = sum(int(r.get("stargazers_count") or 0) for r in public_repos)
    total_forks = sum(int(r.get("forks_count") or 0) for r in public_repos)
    now_dt = datetime.now(timezone.utc)
    active_90d = 0
    for r in public_repos:
        raw_ts = r.get("pushed_at") or r.get("updated_at")
        if raw_ts:
            try:
                dt = datetime.fromisoformat(str(raw_ts).replace("Z", "+00:00"))
                if (now_dt - dt).days <= 90:
                    active_90d += 1
            except ValueError:
                pass

    metrics = {
        "total_repos": total_repos,
        "public_count": len(public_repos),
        "private_count": len(private_repos),
        "orig_count": orig_count,
        "orig_pct": orig_pct,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "active_90d": active_90d,
        "followers": int(prof.get("followers") or 0),
        "following": int(prof.get("following") or 0),
    }

    lang_counts = Counter(r.get("language") for r in public_repos if r.get("language"))
    lang_entries = sorted(lang_counts.items(), key=lambda item: (-item[1], item[0].lower()))
    total_tagged = sum(c for _, c in lang_entries)

    cat_counts = Counter(categorize_key(r) for r in public_repos)
    top_cat, top_cat_count = ("Other", 0)
    non_other = [(c, n) for c, n in cat_counts.items() if c != "Other"]
    if non_other:
        top_cat, top_cat_count = sorted(non_other, key=lambda x: (-x[1], x[0]))[0]
    elif cat_counts:
        top_cat, top_cat_count = cat_counts.most_common(1)[0]

    tech_badges = detect_tech_stack_badges(public_repos)
    milestone_cards = [
        {"rank": "SSS" if total_repos >= 50 else "S", "title": "Portfolio Size", "value": f"{total_repos} Repos", "sub": f"{len(public_repos)} pub · {len(private_repos)} priv", "color": "#2563eb"},
        {"rank": "A+" if orig_pct >= 60 else "A", "title": "Original Work", "value": f"{orig_count} Projects", "sub": f"{orig_pct}% authored by self", "color": "#059669"},
        {"rank": "PRO", "title": "Top Specialty", "value": (top_cat[:14] + "…") if len(top_cat) > 15 else top_cat, "sub": f"{top_cat_count} focused repos", "color": "#7c3aed"},
        {"rank": "LIVE", "title": "Active ≤90d", "value": f"{active_90d} Active", "sub": "Pushed last 90 days", "color": "#d97706"},
        {"rank": "99+", "title": "Tech & Stack", "value": f"{len(lang_entries)} Langs", "sub": f"{len(tech_badges)} frameworks", "color": "#0891b2"},
    ]

    for theme_name in ("dark", "light"):
        with open(os.path.join(output_dir, f"stats-{theme_name}.svg"), "w", encoding="utf-8") as f:
            f.write(_render_stats_card_svg(display_name, metrics, theme_name))
        with open(os.path.join(output_dir, f"langs-{theme_name}.svg"), "w", encoding="utf-8") as f:
            f.write(_render_langs_card_svg(lang_entries, total_tagged, theme_name))
        with open(os.path.join(output_dir, f"milestones-{theme_name}.svg"), "w", encoding="utf-8") as f:
            f.write(_render_milestones_svg(milestone_cards, theme_name))


if __name__ == "__main__":
    print(f"Generating dashboard for: {OWNER}")
    resolve_auth_headers()
    print(f"Using personal token: {bool(PERSONAL_TOKEN)}")
    profile = get_profile(OWNER)
    try:
        repos = get_repos(OWNER)
    except RuntimeError as exc:
        print(f"Aborting update to preserve existing files: {exc}", file=sys.stderr)
        sys.exit(1)

    if not PERSONAL_TOKEN and not any(r.get("private") for r in repos):
        cached_priv = load_cached_private_repos(OWNER)
        if cached_priv:
            print(f"Preserving {len(cached_priv)} cached private repo entries from data/dashboard.json")
            repos = list(repos) + cached_priv

    public_repos, private_repos = split_repos(repos)
    pinned_names = get_pinned_repo_names(OWNER, public_repos)
    print(f"Found {len(repos)} repositories ({len(public_repos)} public, {len(private_repos)} private; pinned: {pinned_names})")

    readme = generate_readme(repos, profile, pinned_names=pinned_names)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    print("README.md updated")

    write_dashboard_json(profile, public_repos, private_repos, pinned_names=pinned_names)
    print("data/dashboard.json updated")

    generate_analytics_svgs(profile, public_repos, private_repos, output_dir="docs/cards")
    print("docs/cards/*.svg updated")

    profile_content = generate_profile_readme(repos, profile, pinned_names=pinned_names)
    profile_status = update_profile_readme(profile_content)
    _write_step_summary(
        OWNER,
        len(public_repos),
        len(private_repos),
        profile_status,
        f"https://{OWNER.lower()}.github.io/{REPO_NAME}/",
    )
    _set_step_output("pat_rejected", "true" if PAT_REJECTED else "false")
