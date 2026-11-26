"""Validate and archive the complete static Blueprint site with reproducible metadata."""
import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import stat
import tarfile
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.targets = set()
        self.links = []
        self.releases = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            self.targets.add(attrs["id"])
        if tag == "a" and attrs.get("name"):
            self.targets.add(attrs["name"])
        if tag == "meta" and attrs.get("name") == "leaninfotheory-release":
            self.releases.append(attrs.get("content"))
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])


def validate(site, files, base_url, latest_tag):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", latest_tag):
        raise ValueError(f"Invalid latest release tag: {latest_tag!r}")
    versions = sorted(path.name for path in site.iterdir() if path.is_dir()
                      and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", path.name))
    if "index.html" not in files or latest_tag not in versions:
        raise ValueError(f"Expected the main index and the {latest_tag} version directory")

    for version in versions:
        index = f"{version}/index.html"
        pdf = f"{version}/blueprint.pdf"
        if index not in files or pdf not in files:
            raise ValueError(f"Missing the HTML or PDF for {version}")
        with (site / pdf).open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                raise ValueError(f"Invalid PDF header in {pdf}")

    pages = {name: Page(site / name) for name in files if name.endswith(".html")}
    for name in ("index.html", f"{latest_tag}/index.html"):
        if pages[name].releases != [latest_tag]:
            raise ValueError(f"{name}: expected one leaninfotheory-release marker for {latest_tag}")
    base = urlsplit(base_url.rstrip("/") + "/")
    if base.scheme not in ("https", "http") or not base.netloc:
        raise ValueError("Expected an absolute HTTP(S) project site URL")
    for name, page in pages.items():
        for link in page.links:
            url = urlsplit(urljoin(urljoin(base.geturl(), name), link))
            if url.netloc != base.netloc or url.scheme != base.scheme:
                continue
            if not url.path.startswith(base.path):
                if link.startswith(("/", "https:", "http:")):
                    continue  # Another project on this Pages origin.
                raise ValueError(f"{name}: link leaves the site tree: {link}")
            path = unquote(url.path[len(base.path):])
            if not path or path.endswith("/") or (site / path).is_dir():
                path = (path.rstrip("/") + "/index.html").lstrip("/")
            if path not in files:
                raise ValueError(f"{name}: missing local target {link}")
            if url.fragment and path in pages and unquote(url.fragment) not in pages[path].targets:
                raise ValueError(f"{name}: missing local fragment {link}")


def package(site, output, base_url, latest_tag):
    if site.is_symlink() or site.is_junction():
        raise ValueError("Expected a regular site directory")
    site = site.resolve(strict=True)
    if not site.is_dir() or output.resolve().is_relative_to(site):
        raise ValueError("Expected a site directory and an output TAR outside it")
    entries = sorted(site.rglob("*"), key=lambda path: path.relative_to(site).as_posix())
    files = {}
    for path in entries:
        mode = path.lstat().st_mode
        if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)) or path.is_junction():
            raise ValueError(f"Expected a regular file or directory: {path}")
        if stat.S_ISREG(mode):
            files[path.relative_to(site).as_posix()] = path.stat().st_size
    if sum(files.values()) >= 1_000_000_000 or any(size > 100 * 1024**2 for size in files.values()):
        raise ValueError("The site exceeds the project hosting limits")
    validate(site, files, base_url, latest_tag)

    with output.open("xb") as archive, tarfile.open(fileobj=archive, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for path in [site, *entries]:
            name = "." if path == site else "./" + path.relative_to(site).as_posix()
            entry = tarfile.TarInfo(name)
            if path.is_dir():
                entry.type = tarfile.DIRTYPE
                entry.mode = 0o755
                tar.addfile(entry)
            else:
                entry.mode = 0o644
                entry.size = files[path.relative_to(site).as_posix()]
                with path.open("rb") as stream:
                    tar.addfile(entry, stream)
    with output.open("rb") as archive:
        digest = hashlib.file_digest(archive, "sha256").hexdigest()
    print(f"Validated {len(files)} site files ({sum(files.values())} bytes).")
    return digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--latest-tag", required=True)
    args = parser.parse_args()
    print(f"Pages TAR SHA-256: {package(args.site, args.output, args.base_url, args.latest_tag)}")
