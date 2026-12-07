"""
Static website: renders the ranked opportunities to a single HTML page, which
the daily workflow publishes to GitHub Pages.
"""

import os
from datetime import date
from html import escape
from urllib.parse import urlparse

OUTPUT_DIR = "site"

STYLE = """
body { font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; color: #1f2328; }
h1 { margin-bottom: 0.2rem; }
.meta { color: #59636e; margin-top: 0; }
ol { padding-left: 1.4rem; }
li { margin-bottom: 1.2rem; }
li a { font-weight: 600; color: #0969da; text-decoration: none; }
li a:hover { text-decoration: underline; }
.score { font-family: ui-monospace, monospace; color: #59636e; margin-right: 0.4rem; }
.details { color: #59636e; font-size: 0.92rem; }
"""


def safe_url(url):
    """Only link http(s) URLs, so a scraped javascript: link can't run on the page."""
    try:
        scheme = urlparse(url or "").scheme
    except ValueError:
        return "#"
    return url if scheme in ("http", "https") else "#"


def render_page(scored_opportunities, generated_on=None):
    """Build the HTML page. Takes (score, opportunity) tuples, best first."""
    generated_on = generated_on or date.today().isoformat()

    items = []
    for score, opp in scored_opportunities:
        fields = [opp["deadline_text"], opp["prize_amount"], opp["organization"]]
        # The UK source often repeats the organisation as the location.
        if opp["location"] != opp["organization"]:
            fields.append(opp["location"])
        details = " &middot; ".join(escape(str(value)) for value in fields if value)
        items.append(
            f"<li><span class='score'>{score:.3f}</span>"
            f"<a href='{escape(safe_url(opp['url']))}'>{escape(opp['title'])}</a>"
            f"<div class='details'>{details}</div></li>"
        )

    noun = "hackathon" if len(items) == 1 else "hackathons"
    body = f"<ol>{''.join(items)}</ol>" if items else "<p>No open hackathons right now.</p>"

    return (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>Opportunity Radar</title><style>{STYLE}</style></head><body>"
        "<h1>Opportunity Radar</h1>"
        f"<p class='meta'>{len(items)} open {noun}, ranked by match to my profile. Updated {generated_on}.</p>"
        f"{body}</body></html>"
    )


def write_site(scored_opportunities, output_dir=OUTPUT_DIR):
    """Write index.html into output_dir and return its path."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(render_page(scored_opportunities))
    return path
