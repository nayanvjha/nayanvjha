"""Fetch the public GitHub data the profile renders. Standard library only.

Token: GITHUB_TOKEN from the environment, else `gh auth token`. Only public,
already-visible data is written: aggregate contribution counts (the logged-out
profile shows the same total), public repositories and public events. No private
repository names, descriptions or URLs ever reach disk.
"""
import json, os, subprocess, urllib.request, datetime

USER = os.environ.get("PROFILE_USER", "nayanvjha")
API = "https://api.github.com"


def token():
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if t:
        return t
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def _req(url, data=None, headers=None):
    h = {"Authorization": f"bearer {token()}", "User-Agent": "profile-builder",
         "Accept": "application/vnd.github+json"}
    h.update(headers or {})
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


GQL = """
query($login:String!){
  user(login:$login){
    createdAt
    contributionsCollection{
      totalCommitContributions
      totalPullRequestContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date contributionCount weekday } }
      }
    }
    pullRequests(states:MERGED){ totalCount }
    repositories(privacy:PUBLIC, isFork:false, first:100, orderBy:{field:PUSHED_AT,direction:DESC}){
      totalCount
      nodes{ name description url primaryLanguage{name} stargazerCount pushedAt homepageUrl isArchived }
    }
  }
}"""


def collect():
    d = _req(f"{API}/graphql", {"query": GQL, "variables": {"login": USER}})
    if "errors" in d:
        raise SystemExit("GraphQL error: " + json.dumps(d["errors"])[:300])
    u = d["data"]["user"]
    c = u["contributionsCollection"]
    cal = c["contributionCalendar"]
    days = [day for w in cal["weeks"] for day in w["contributionDays"]]
    active = [x for x in days if x["contributionCount"] > 0]
    peak = max(days, key=lambda x: x["contributionCount"])

    # Longest run of consecutive days with at least one contribution.
    best = run = 0
    for x in days:
        run = run + 1 if x["contributionCount"] > 0 else 0
        best = max(best, run)

    repos = [r for r in u["repositories"]["nodes"] if not r["isArchived"]]
    # Recently pushed public repositories. The profile repository itself is
    # excluded: the daily rebuild pushes to it, so it would always be first and
    # would say nothing about the work.
    recent = [{"name": r["name"], "url": r["url"], "pushed": r["pushedAt"][:10],
               "language": (r["primaryLanguage"] or {}).get("name") or ""}
              for r in repos if r["name"].lower() != USER.lower()][:3]
    langs = {}
    for r in repos:
        if r["primaryLanguage"]:
            langs[r["primaryLanguage"]["name"]] = langs.get(r["primaryLanguage"]["name"], 0) + 1

    return {
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        "user": USER,
        "createdAt": u["createdAt"][:10],
        "weeks": [[day["contributionCount"] for day in w["contributionDays"]] for w in cal["weeks"]],
        "weekStart": [w["contributionDays"][0]["date"] for w in cal["weeks"]],
        "totals": {
            "contributions": cal["totalContributions"],
            "commits": c["totalCommitContributions"],
            "prs": c["totalPullRequestContributions"],
            "mergedPrs": u["pullRequests"]["totalCount"],
            "repos": u["repositories"]["totalCount"],
            "reposWithCommits": c["totalRepositoriesWithContributedCommits"],
            "activeDays": len(active),
            "longestStreak": best,
            "peak": peak["contributionCount"],
            "peakDate": peak["date"],
        },
        "languages": sorted(langs.items(), key=lambda kv: -kv[1]),
        "recent": recent,
    }


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "data", "github.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    data = collect()
    with open(out, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    print("wrote", os.path.normpath(out), data["totals"])
