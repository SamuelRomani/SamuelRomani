"""Busca na API GraphQL do GitHub tudo que os SVGs precisam.

Com um token pessoal (secret PROFILE_TOKEN) os repositórios privados entram
nas contas. Com o GITHUB_TOKEN padrão do Actions, só os públicos.
"""
import json
import os
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

API = "https://api.github.com/graphql"

QUERY = """
query($login: String!, $from: DateTime, $to: DateTime) {
  user(login: $login) {
    name
    createdAt
    followers { totalCount }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        name
        description
        url
        homepageUrl
        isPrivate
        isArchived
        stargazerCount
        pushedAt
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""

YEAR_QUERY = """
query($login: String!, $from: DateTime, $to: DateTime) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      restrictedContributionsCount
    }
  }
}
"""


def _post(token, query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-svg-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch(login, token, ignore_languages=()):
    now = datetime.now(timezone.utc)
    data = _post(token, QUERY, {"login": login, "from": _iso(now - timedelta(days=365)), "to": _iso(now)})
    user = data["user"]
    cc = user["contributionsCollection"]

    # Commits desde a criação da conta, um ano por vez (limite da API).
    created = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    total_commits = 0
    start = created
    while start < now:
        end = min(start + timedelta(days=365), now)
        y = _post(token, YEAR_QUERY, {"login": login, "from": _iso(start), "to": _iso(end)})
        total_commits += y["user"]["contributionsCollection"]["totalCommitContributions"]
        start = end

    # Repositórios arquivados ficam fora das contas, das linguagens e dos cards.
    repos = [r for r in user["repositories"]["nodes"] if not r["isArchived"]]
    lang_size, lang_color = Counter(), {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            if name in ignore_languages:
                continue
            lang_size[name] += e["size"]
            lang_color[name] = e["node"]["color"] or "#8b949e"
    total = sum(lang_size.values()) or 1
    languages = [
        {"name": n, "color": lang_color[n], "pct": s * 100 / total}
        for n, s in lang_size.most_common()
    ]

    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]

    return {
        "login": login,
        "name": user["name"] or login,
        "followers": user["followers"]["totalCount"],
        "contributions_year": cc["contributionCalendar"]["totalContributions"],
        "commits_year": cc["totalCommitContributions"],
        "prs_year": cc["totalPullRequestContributions"],
        "issues_year": cc["totalIssueContributions"],
        "private_year": cc["restrictedContributionsCount"],
        "commits_total": total_commits,
        "repo_count": len(repos),
        "private_repo_count": sum(r["isPrivate"] for r in repos),
        "stars": sum(r["stargazerCount"] for r in repos),
        "repos": {r["name"]: r for r in repos},
        "archived": {r["name"] for r in user["repositories"]["nodes"] if r["isArchived"]},
        "languages": languages,
        "weeks": cc["contributionCalendar"]["weeks"],
        "days": days,
        "streaks": _streaks(days),
        "generated_at": now,
    }


def _streaks(days):
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] else 0
        best = max(best, cur)
    # Sequência atual: hoje sem contribuição ainda não quebra.
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"]:
            current += 1
        elif i == 0:
            continue
        else:
            break
    top = max(days, key=lambda d: d["contributionCount"]) if days else None
    active = sum(1 for d in days if d["contributionCount"])
    return {"best": best, "current": current, "top_day": top, "active_days": active}
