import os, json, html, urllib.request

USER = os.environ["USERNAME"]
TOKEN = os.environ["GITHUB_TOKEN"]

BG1, BG2 = "#004741", "#00302c"
CREAM, BORDER = "#F0EDE4", "#7fa59d"
PALETTE = ["#F0EDE4", "#7fa59d", "#3f8f84", "#b7d3cc", "#2a6b62"]


def api(url, data=None, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, data=data, headers={
        "Authorization": f"bearer {TOKEN}", "Accept": accept})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


QUERY = """
query($login:String!){ user(login:$login){
  pullRequests{totalCount}
  issues{totalCount}
  contributionsCollection{totalCommitContributions}
  repositoriesContributedTo(first:1, contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
    nodes{ stargazerCount
      languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{name} } } } }
}}"""

u = api("https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": USER}}).encode())["data"]["user"]

stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
prs = u["pullRequests"]["totalCount"]
issues = u["issues"]["totalCount"]
contrib = u["repositoriesContributedTo"]["totalCount"]
commits = u["contributionsCollection"]["totalCommitContributions"]  # last year (fallback)
try:
    commits = api(f"https://api.github.com/search/commits?q=author:{USER}&per_page=1")["total_count"]
except Exception:
    pass

langs = {}
for r in u["repositories"]["nodes"]:
    for e in r["languages"]["edges"]:
        langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
top = sorted(langs.items(), key=lambda x: -x[1])[:5]
total = sum(v for _, v in top) or 1

DEFS = f"""<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient></defs>
<rect x="1" y="1" width="398" height="168" rx="18" fill="url(#g)" stroke="{BORDER}" stroke-width="1.5"/>"""
FONT = 'font-family="Segoe UI, Ubuntu, Arial, sans-serif"'


def stats_svg():
    rows = [("Total Stars", stars), ("Total Commits", commits), ("Total PRs", prs),
            ("Total Issues", issues), ("Contributed to", contrib)]
    body = f'<text x="24" y="36" {FONT} font-size="20" font-weight="700" fill="{CREAM}">Stats</text>'
    for i, (k, v) in enumerate(rows):
        y = 66 + i * 24
        body += (f'<text x="24" y="{y}" {FONT} font-size="14" fill="{CREAM}" fill-opacity="0.8">{k}</text>'
                 f'<text x="200" y="{y}" {FONT} font-size="15" font-weight="700" fill="{CREAM}" text-anchor="end">{v}</text>')
    body += (f'<circle cx="305" cy="92" r="42" fill="none" stroke="{BORDER}" stroke-width="2" stroke-opacity="0.5"/>'
             f'<text x="305" y="102" {FONT} font-size="30" font-weight="700" fill="{CREAM}" text-anchor="middle">{commits}</text>'
             f'<text x="305" y="152" {FONT} font-size="11" fill="{CREAM}" fill-opacity="0.7" text-anchor="middle">commits</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="170" viewBox="0 0 400 170">{DEFS}{body}</svg>'


def langs_svg():
    body = f'<text x="24" y="36" {FONT} font-size="20" font-weight="700" fill="{CREAM}">Top Languages</text>'
    C = 2 * 3.14159265 * 40
    off = 0
    donut = f'<g transform="translate(305 98) rotate(-90)"><circle r="40" fill="none" stroke="{BG2}" stroke-width="16"/>'
    for i, (name, size) in enumerate(top):
        frac = size / total
        L = frac * C
        donut += (f'<circle r="40" fill="none" stroke="{PALETTE[i]}" stroke-width="16" '
                  f'stroke-dasharray="{L:.2f} {C - L:.2f}" stroke-dashoffset="{-off:.2f}"/>')
        off += L
        y = 66 + i * 24
        body += (f'<rect x="24" y="{y - 11}" width="12" height="12" rx="3" fill="{PALETTE[i]}"/>'
                 f'<text x="44" y="{y}" {FONT} font-size="14" fill="{CREAM}">{html.escape(name)}</text>'
                 f'<text x="180" y="{y}" {FONT} font-size="13" fill="{CREAM}" fill-opacity="0.8" text-anchor="end">{frac*100:.1f}%</text>')
    donut += "</g>"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="170" viewBox="0 0 400 170">{DEFS}{body}{donut}</svg>'


os.makedirs("profile", exist_ok=True)
open("profile/stats.svg", "w").write(stats_svg())
open("profile/langs.svg", "w").write(langs_svg())
print("done:", stars, commits, prs, issues, contrib, top)
