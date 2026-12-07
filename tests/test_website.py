from src.website import render_page, write_site

OPP = {
    "title": "AI <Agents> Hack",
    "url": "https://example.com/?a=1&b=2",
    "deadline_text": "6 Feb 2027 - 7 Feb 2027",
    "prize_amount": None,
    "organization": "University of Exeter",
    "location": "Exeter",
}


def test_render_page_lists_opportunities_in_order_with_escaping():
    second = dict(OPP, title="Second")
    html = render_page([(0.9, OPP), (0.5, second)], generated_on="2026-12-06")

    assert "2 open hackathons" in html
    assert "Updated 2026-12-06" in html
    assert "AI &lt;Agents&gt; Hack" in html
    assert "https://example.com/?a=1&amp;b=2" in html
    assert html.index("AI &lt;Agents&gt;") < html.index("Second")


def test_render_page_skips_missing_fields():
    html = render_page([(0.9, OPP)])

    assert "None" not in html
    assert "University of Exeter" in html


def test_render_page_handles_no_opportunities():
    assert "No open hackathons right now." in render_page([])


def test_write_site_creates_index(tmp_path):
    path = write_site([(0.9, OPP)], output_dir=tmp_path / "site")

    assert (tmp_path / "site" / "index.html").read_text(encoding="utf-8").startswith("<!DOCTYPE html>")
    assert str(path).endswith("index.html")


def test_render_page_does_not_repeat_location_matching_organization():
    html = render_page([(0.9, dict(OPP, location="University of Exeter"))])

    assert html.count("University of Exeter") == 1


def test_non_http_links_are_dropped():
    opp = dict(OPP, url="javascript:alert(1)")
    html = render_page([(0.5, opp)])
    assert "javascript:" not in html
    assert "href='#'" in html


def test_malformed_links_are_dropped():
    html = render_page([(0.5, dict(OPP, url="http://[broken"))])
    assert "href='#'" in html
