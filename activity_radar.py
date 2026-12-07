#!/usr/bin/env python3
"""Рисует «Activity overview» (крест: Code review / Issues / Commits / Pull requests)
по данным GitHub GraphQL за последний год. Пишет assets/activity.dark.svg и activity.light.svg."""
import json, os, urllib.request

USER = os.environ.get("GH_USER", "Unc00lkid")
TOKEN = os.environ["GH_TOKEN"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
    }
  }
}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        c = json.load(r)["data"]["user"]["contributionsCollection"]
    return {
        "commits": c["totalCommitContributions"],
        "issues": c["totalIssueContributions"],
        "prs": c["totalPullRequestContributions"],
        "review": c["totalPullRequestReviewContributions"],
    }


THEMES = {
    "dark": dict(text="#8b949e", axis="#3fb950", fill="#3fb950", fill_op="0.25"),
    "light": dict(text="#57606a", axis="#1a7f37", fill="#1a7f37", fill_op="0.2"),
}


def render(d, t):
    W, H, cx, cy, R = 480, 320, 240, 160, 105
    total = sum(d.values()) or 1
    p = {k: v / total for k, v in d.items()}
    pts = [
        (cx, cy - R * p["review"]),   # top
        (cx + R * p["issues"], cy),   # right
        (cx, cy + R * p["prs"]),      # bottom
        (cx - R * p["commits"], cy),  # left
    ]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    pct = lambda k: f"{round(p[k] * 100)}%" if d[k] else ""
    c = THEMES[t]
    f = "font-family=\"-apple-system,Segoe UI,Helvetica,Arial,sans-serif\" font-size=\"12\""
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{c["axis"]}"/>' for x, y in pts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Activity overview">
  <g stroke="{c['axis']}" stroke-width="2">
    <line x1="{cx}" y1="{cy-R-18}" x2="{cx}" y2="{cy+R+18}"/>
    <line x1="{cx-R-18}" y1="{cy}" x2="{cx+R+18}" y2="{cy}"/>
  </g>
  <polygon points="{poly}" fill="{c['fill']}" fill-opacity="{c['fill_op']}" stroke="{c['axis']}" stroke-width="2" stroke-linejoin="round"/>
  {dots}
  <g fill="{c['text']}" {f}>
    <text x="{cx}" y="{cy-R-26}" text-anchor="middle">Code review</text>
    <text x="{cx}" y="{cy-R-40}" text-anchor="middle">{pct('review')}</text>
    <text x="{cx+R+26}" y="{cy+4}">Issues</text>
    <text x="{cx+R+26}" y="{cy-10}">{pct('issues')}</text>
    <text x="{cx}" y="{cy+R+36}" text-anchor="middle">{pct('prs')}</text>
    <text x="{cx}" y="{cy+R+52}" text-anchor="middle">Pull requests</text>
    <text x="{cx-R-26}" y="{cy-10}" text-anchor="end">{pct('commits')}</text>
    <text x="{cx-R-26}" y="{cy+4}" text-anchor="end">Commits</text>
  </g>
</svg>
"""


if __name__ == "__main__":
    data = fetch()
    os.makedirs("assets", exist_ok=True)
    for theme in THEMES:
        with open(f"assets/activity.{theme}.svg", "w", encoding="utf-8") as fh:
            fh.write(render(data, theme))
    print(data)
