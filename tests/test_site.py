"""Every page answers, the bare domain redirects, and nothing on a page points at a missing file."""

from html.parser import HTMLParser

import pytest

from app import app

PAGES = ["/", "/about", "/projects", "/team", "/dropabeat"]


class LinkCollector(HTMLParser):
    """Collects the site's own URLs from href and src attributes."""

    def __init__(self):
        super().__init__()
        self.urls = set()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value and value.startswith(("/", "#")):
                self.urls.add(value)
            if name == "id":
                self.ids.add(value)


@pytest.fixture
def client():
    return app.test_client()


def collect(client, path):
    collector = LinkCollector()
    collector.feed(client.get(path).get_data(as_text=True))
    return collector


def test_pages_list_covers_every_route():
    routes = {
        rule.rule
        for rule in app.url_map.iter_rules()
        if "GET" in rule.methods and not rule.arguments and "." not in rule.rule
    }
    assert routes == set(PAGES)


@pytest.mark.parametrize("path", PAGES)
def test_page_answers_with_html(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert "<title>" in response.get_data(as_text=True)


@pytest.mark.parametrize("path", PAGES)
def test_links_and_files_on_the_page_exist(client, path):
    page = collect(client, path)
    assert page.urls, f"{path} has no links to check"
    for url in page.urls:
        target, _, fragment = url.partition("#")
        if target:
            assert client.get(target).status_code < 400, f"{path} points at {url}"
        if fragment:
            ids = collect(client, target).ids if target else page.ids
            assert fragment in ids, f"{path} points at {url}, which has no such section"


def test_unknown_page_is_404(client):
    assert client.get("/no-such-page").status_code == 404


@pytest.mark.parametrize("path", ["/", "/team", "/projects?from=card&x=1"])
def test_bare_domain_redirects_to_www(client, path):
    response = client.get(path, base_url="https://plantseedscook.com")
    assert response.status_code == 301
    assert response.headers["Location"] == "https://www.plantseedscook.com" + path


def test_www_is_not_redirected(client):
    assert client.get("/", base_url="https://www.plantseedscook.com").status_code == 200
