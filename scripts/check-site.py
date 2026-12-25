"""Check a freshly generated Hugo site using the Python standard library."""

import json
import os
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

SITE = "https://www.foodfoundationsproject.org"
PUBLIC = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
REQUIRED_PAGES = {"/", "/blog/", "/contact/", "/curriculum/", "/family-resources/",
                  "/meet-the-team/", "/privacy-policy/", "/tos/"}
VERCEL_SCRIPTS = {"/_vercel/insights/script.js", "/_vercel/speed-insights/script.js"}
errors = []


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.json_ld = []
        self.reading_json = False
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        self.reading_json = tag == "script" and attrs.get("type") == "application/ld+json"

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading_json = False

    def handle_data(self, data):
        if self.reading_json:
            self.json_ld.append(data)

    def tags(self, name):
        return (attrs for tag, attrs in self.elements if tag == name)

    def meta(self, name):
        return next((a.get("content") for a in self.tags("meta")
                     if name in (a.get("name"), a.get("property"))), None)


def check(condition, message):
    if not condition:
        errors.append(message)


def local_target(path):
    target = PUBLIC / unquote(path).lstrip("/")
    if target.is_file():
        return target
    return target / "index.html"


@lru_cache(maxsize=None)
def read_page(file):
    return Page(file)


def check_reference(page_path, value, *, anchor=False):
    url = urlsplit(urljoin(SITE + page_path, value))
    if url.scheme not in {"http", "https"} or url.netloc != urlsplit(SITE).netloc:
        return
    if url.path in VERCEL_SCRIPTS:
        return
    target = local_target(url.path)
    if not target.is_file():
        errors.append(f"{page_path} links to missing output {value}")
    elif anchor and url.fragment and target.suffix == ".html":
        fragment = unquote(url.fragment.split(":~:", 1)[0])
        if fragment:
            ids = {attrs.get("id") for _, attrs in read_page(target).elements}
            check(fragment in ids, f"{page_path} links to missing anchor {value}")


def check_page(path, page, *, missing_page=False):
    check(len(list(page.tags("h1"))) == 1, f"{path} must have one H1")
    check(any(tag == "main" and attrs.get("id") == "main-content"
              for tag, attrs in page.elements), f"{path} has no main content target")
    noindex = "noindex" in (page.meta("robots") or "")
    preview = os.environ.get("VERCEL_ENV") == "preview"
    check(noindex == (preview or missing_page), f"{path} has an unexpected robots directive")
    if not missing_page:
        canonicals = [a.get("href") for a in page.tags("link") if a.get("rel") == "canonical"]
        check(canonicals == [SITE + path], f"{path} has an incorrect canonical URL")
        check(bool(page.meta("description")), f"{path} has no meta description")
        og_image = page.meta("og:image")
        check(bool(og_image), f"{path} has no social sharing image")
        if og_image:
            check_reference(path, og_image)
    for tag, attrs in page.elements:
        for attr in ("href", "src", "poster"):
            if attrs.get(attr):
                check_reference(path, attrs[attr], anchor=(tag == "a"))
        if attrs.get("srcset"):
            for source in attrs["srcset"].split(","):
                candidate = source.strip().split()
                if candidate:
                    check_reference(path, candidate[0])
        if tag == "a" and "docs.google.com/forms/" in attrs.get("href", ""):
            check(not urlsplit(attrs["href"]).path.endswith("/edit"),
                  f"{path} links to a Google Forms editor")

    schema = []
    for value in page.json_ld:
        try:
            schema.append(json.loads(value))
        except json.JSONDecodeError as error:
            errors.append(f"{path} has invalid JSON-LD: {error}")
    if path == "/":
        types = {item.get("@type") for entry in schema for item in entry.get("@graph", [])}
        if not noindex:
            check({"Organization", "WebSite"} <= types, "Homepage is missing organization or website schema")
        check(any("icon" in a.get("rel", "").split() for a in page.tags("link")),
              "Homepage has no favicon")
        scripts = {attrs.get("src") for attrs in page.tags("script")}
        expected = VERCEL_SCRIPTS if os.environ.get("VERCEL_ENV") == "production" else set()
        check(scripts & VERCEL_SCRIPTS == expected, "Unexpected Vercel telemetry on the homepage")
    elif not noindex and path.startswith("/blog/") and path != "/blog/":
        check(any(entry.get("@type") == "BlogPosting" for entry in schema),
              f"{path} has no BlogPosting schema")
    if path == "/contact/":
        required = {a.get("name") for tag, a in page.elements
                    if tag in {"input", "textarea"} and "required" in a}
        check({"name", "email", "message"} <= required, "Contact form fields must be required")
        autocomplete = {(a.get("name"), a.get("autocomplete")) for a in page.tags("input")}
        check({("name", "name"), ("email", "email")} <= autocomplete,
              "Contact name and email fields must have the matching autocomplete values")


def main():
    try:
        robots = (PUBLIC / "robots.txt").read_text(encoding="utf-8").splitlines()
        sitemap = ET.parse(PUBLIC / "sitemap.xml")
    except (OSError, ET.ParseError) as error:
        sys.exit(f"Could not read generated crawl files: {error}")

    sitemap_directive = f"Sitemap: {SITE}/sitemap.xml"
    preview = os.environ.get("VERCEL_ENV") == "preview"
    check((sitemap_directive in robots) != preview, "robots.txt has an unexpected sitemap directive")

    urls = [node.text or "" for node in sitemap.findall(".//{*}loc")]
    check(len(urls) == len(set(urls)), "Sitemap contains duplicate URLs")
    paths = set()
    for url in urls:
        if not url.startswith(SITE + "/"):
            errors.append(f"Sitemap has a non-production URL: {url}")
            continue
        paths.add(urlsplit(url).path)
    check(REQUIRED_PAGES <= paths, f"Pages missing from sitemap: {sorted(REQUIRED_PAGES - paths)}")
    check(any(path.startswith("/blog/") and path != "/blog/" for path in paths),
          "Sitemap has no blog posts")

    for path in sorted(paths | {"/404.html"}):
        file = local_target(path)
        if file.is_file():
            check_page(path, read_page(file), missing_page=(path == "/404.html"))
        else:
            errors.append(f"Missing page: {path}")

    try:
        index = json.loads((PUBLIC / "searchindex.json").read_text(encoding="utf-8"))
        check(bool(index), "Search index has no entries")
    except (OSError, ValueError) as error:
        errors.append(f"Invalid search index: {error}")
    if errors:
        sys.exit("\n".join(sorted(set(errors))))
    print(f"Checked {len(paths)} sitemap pages, the 404 page, crawl files, and the search index.")


if __name__ == "__main__":
    main()
