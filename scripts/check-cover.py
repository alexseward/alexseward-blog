"""Build a local preview and inspect an essay cover in Chromium, without network access."""
import argparse
import csv
import io
import mimetypes
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://alexseward.com"


def check(browser, site, name, article_url, output, width, height, theme):
    page = browser.new_page(viewport={"width": width, "height": height},
                            color_scheme=theme, reduced_motion="reduce", offline=True)

    def local(route):
        url = urlsplit(route.request.url)
        path = (site / unquote(url.path).lstrip("/")).resolve()
        if url.netloc != "alexseward.com" or (path != site and site not in path.parents):
            return route.abort()
        if path.is_dir():
            path /= "index.html"
        if not path.is_file():
            return route.fulfill(status=404)
        route.fulfill(body=path.read_bytes(), content_type=mimetypes.guess_type(path)[0])

    page.route("**/*", local)
    page.set_default_timeout(5000)
    try:
        for part, url, selector in [
            ("article", article_url, ".article-header .essay-cover"),
            ("home", "/", ".lead-essay .essay-cover"),
        ]:
            response = page.goto(ORIGIN + url)
            if not response.ok:
                raise RuntimeError(f"Could not open {url} in the preview")
            image = page.locator(selector)
            src = image.get_attribute("src")
            if part == "article":
                article_src = src
                kind = "generated" if src.startswith("/art/generated/") else "bespoke"
                if not Path(src).name.startswith(name + "."):
                    raise RuntimeError(f"Unexpected cover for {name}: {src}")
            elif src != article_src:
                if page.locator(".lead-essay h1 a").get_attribute("href") == article_url:
                    raise RuntimeError("The homepage and article covers differ")
                continue
            image.evaluate("img => img.decode()")
            if image.get_attribute("alt") != "" or not image.is_visible():
                raise RuntimeError("Expected visible decorative artwork")
            if page.locator("html").get_attribute("data-theme") != theme:
                raise RuntimeError("Theme did not load")
            if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                raise RuntimeError(f"Horizontal overflow on {url}")
            page.screenshot(path=output / f"{part}-{width}-{theme}.png")
            if part == "article" and width == 390:
                image.evaluate("img => img.style.width = '105px'")
                image.screenshot(path=output / f"thumbnail-{theme}.png")
        print(f"{width}px {theme} passed, {kind} artwork")
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Markdown filename without .md")
    name = parser.parse_args().name
    if "/" in name or "\\" in name or not (ROOT / "content/posts" / (name + ".md")).is_file():
        parser.error("Expected a post filename without .md")
    listing = subprocess.check_output(["hugo", "list", "all"], cwd=ROOT, encoding="utf-8")
    pages = csv.DictReader(io.StringIO(listing))
    post = next(row for row in pages if Path(row["path"]) == Path("content/posts") / (name + ".md"))
    article_url = urlsplit(post["permalink"]).path
    output = Path(tempfile.mkdtemp(prefix="cover-review-"))
    print(f"Review screenshots in {output}")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        site = Path(tmp).resolve()
        subprocess.run(["hugo", "--minify", "--buildDrafts", "--buildFuture",
                        "--destination", str(site)], cwd=ROOT, check=True)
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        for width, height in [(390, 844), (1366, 900)]:
            for theme in ["light", "dark"]:
                check(browser, site, name, article_url, output, width, height, theme)
        browser.close()


if __name__ == "__main__":
    main()
