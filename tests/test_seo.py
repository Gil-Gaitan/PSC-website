"""robots.txt, the sitemap, and the tags search engines and link previews read."""

from html.parser import HTMLParser
from xml.etree import ElementTree

import pytest

from app import CANONICAL_ORIGIN, app

SITEMAP_NAMESPACE = {"sitemap": "http://www.sitemaps.org/schemas/sitemap/0.9"}
FILES = {"/robots.txt", "/sitemap.xml", "/favicon.ico"}


class Page(HTMLParser):
    """Collects the head's meta and link tags, and links that open a new tab."""

    def __init__(self, html):
        super().__init__()
        self.meta = {}
        self.links = {}
        self.new_tab_rels = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and "content" in attrs:
            self.meta[attrs.get("property") or attrs.get("name")] = attrs["content"]
        if tag == "link":
            self.links[attrs["rel"]] = attrs["href"]
        if tag == "a" and attrs.get("target") == "_blank":
            self.new_tab_rels.append(attrs.get("rel", ""))


@pytest.fixture
def client():
    return app.test_client()


def public_paths():
    return sorted(
        rule.rule
        for rule in app.url_map.iter_rules()
        if "GET" in rule.methods and not rule.arguments and rule.rule not in FILES
    )


def test_robots_points_at_the_sitemap(client):
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    assert f"Sitemap: {CANONICAL_ORIGIN}/sitemap.xml" in response.get_data(as_text=True)


def test_sitemap_lists_every_page(client):
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    assert response.mimetype == "application/xml"
    root = ElementTree.fromstring(response.get_data())
    urls = [loc.text for loc in root.findall("sitemap:url/sitemap:loc", SITEMAP_NAMESPACE)]
    assert sorted(urls) == [CANONICAL_ORIGIN + path for path in public_paths()]


@pytest.mark.parametrize("path", public_paths())
def test_page_has_canonical_and_preview_tags(client, path):
    page = Page(client.get(path + "?utm_source=x").get_data(as_text=True))
    assert page.links["canonical"] == CANONICAL_ORIGIN + path
    assert page.meta["og:url"] == CANONICAL_ORIGIN + path
    for name in ("description", "og:title", "og:description"):
        assert page.meta[name].strip()
        assert "\n" not in page.meta[name]
    image = page.meta["og:image"].removeprefix(CANONICAL_ORIGIN)
    for url in (image, page.links["icon"], page.links["apple-touch-icon"]):
        assert client.get(url).status_code == 200


@pytest.mark.parametrize("path", public_paths())
def test_new_tab_links_are_noopener(client, path):
    page = Page(client.get(path).get_data(as_text=True))
    assert all("noopener" in rel for rel in page.new_tab_rels)


def test_favicon_ico_redirects(client):
    response = client.get("/favicon.ico", follow_redirects=True)
    assert response.status_code == 200
    assert response.mimetype == "image/svg+xml"
