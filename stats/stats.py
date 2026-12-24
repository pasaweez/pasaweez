"""Draw the stats picture: three counts for the last year and a calendar of the last 14 weeks.

Run `python3 stats/stats.py <folder> <login>`. It needs the GitHub CLI, signed in.
"""
import json
import subprocess
import sys
from pathlib import Path

QUERY = """query($login: String!) { user(login: $login) {
  contributionsCollection { totalPullRequestContributions
    contributionCalendar { totalContributions weeks { contributionDays { weekday contributionCount } } } }
  repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) { totalCount } } }"""
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
# number, label, then squares for 0, 1 to 9, 10 to 49, and 50 or more contributions in a day
THEMES = {"light": ("#1f2328", "#59636e", ("#eaeef2", "#b6bec7", "#6e7781", "#1f2328")),
          "dark": ("#f0f6fc", "#9198a1", ("#21262d", "#4b535d", "#8b949e", "#f0f6fc"))}


def level(n):
    return (n > 0) + (n >= 10) + (n >= 50)


def draw(user, theme):
    ink, soft, squares = THEMES[theme]
    year = user["contributionsCollection"]
    calendar = year["contributionCalendar"]
    counts = [(calendar["totalContributions"], "contributions"),
              (year["totalPullRequestContributions"], "pull requests"),
              (user["repositories"]["totalCount"], "public repos")]
    label_x = 28 + 26 * max(len(str(n)) for n, _ in counts)
    out = ""
    for i, (n, label) in enumerate(counts):
        y = 44 + i * 62
        out += (f'<text x="0" y="{y}" font-size="42" font-weight="600" fill="{ink}">{n}</text>'
                f'<text x="{label_x}" y="{y}" font-size="24" fill="{soft}">{label}</text>')
    for i, week in enumerate(calendar["weeks"][-14:]):
        for day in week["contributionDays"]:
            out += (f'<rect x="{462 + i * 27}" y="{3 + day["weekday"] * 27}" width="21" height="21" rx="4" '
                    f'fill="{squares[level(day["contributionCount"])]}"/>')
    alt = ", ".join(f"{n} {label}" for n, label in counts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 192" width="840" height="192" role="img" '
            f'aria-label="{alt}" font-family="{FONT}">{out}</svg>\n')


if __name__ == "__main__":
    assert [level(n) for n in (0, 1, 9, 10, 49, 50)] == [0, 1, 1, 2, 2, 3]
    folder, login = Path(sys.argv[1]), sys.argv[2]
    reply = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={login}"],
                           check=True, stdout=subprocess.PIPE).stdout
    user = json.loads(reply)["data"]["user"]
    folder.mkdir(exist_ok=True)
    for theme in THEMES:
        (folder / f"{theme}.svg").write_text(draw(user, theme))
