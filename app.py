from xml.sax.saxutils import escape

from flask import Flask, Response, redirect, render_template, request, url_for
from content.projects_data import PROJECTS
from content.team_data import TEAM_MEMBERS
from content.dropabeat_data import DEFAULT_TRACKS
from content.apps_data import APPS
app = Flask(__name__, static_folder="static", static_url_path="/static")

# The site's address is www. Send the bare domain there with a permanent redirect,
# keeping the path and query string.
APEX_HOST = "plantseedscook.com"
CANONICAL_ORIGIN = "https://www.plantseedscook.com"


@app.before_request
def redirect_apex_to_www():
    if request.host.partition(":")[0].lower() == APEX_HOST:
        query = request.query_string.decode()
        target = CANONICAL_ORIGIN + request.path + ("?" + query if query else "")
        return redirect(target, code=301)


@app.route("/")
def index():
    featured = [project for project in PROJECTS if project.get("featured")]
    return render_template("index.html", projects=featured)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/projects")
def projects():
    return render_template("projects.html", projects=PROJECTS, apps=APPS)


@app.route("/team")
def team():
    return render_template("team.html", team_members=TEAM_MEMBERS)


@app.route("/dropabeat")
def dropabeat():
    return render_template("dropabeat.html", tracks=DEFAULT_TRACKS)


@app.context_processor
def inject_canonical():
    return {
        "canonical_origin": CANONICAL_ORIGIN,
        "canonical_url": CANONICAL_ORIGIN + request.path,
    }


@app.route("/robots.txt")
def robots_txt():
    body = f"User-agent: *\nAllow: /\n\nSitemap: {CANONICAL_ORIGIN}/sitemap.xml\n"
    return Response(body, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    """Every public page. Add new pages here."""
    paths = [url_for(name) for name in ("index", "about", "projects", "team", "dropabeat")]
    urls = "".join(f"  <url><loc>{escape(CANONICAL_ORIGIN + path)}</loc></url>\n" for path in paths)
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}</urlset>\n"
    )
    return Response(body, mimetype="application/xml")


@app.route("/favicon.ico")
def favicon():
    return redirect(url_for("static", filename="images/favicon.svg"), code=301)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
