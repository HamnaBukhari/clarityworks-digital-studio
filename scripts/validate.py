"""Dependency-free checks for local links, assets, anchors, and fallback drift."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import subprocess
import sys

from sync_components import generated_components

ROOT = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.ids = set()
        self.errors = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                self.errors.append(f"duplicate id: {attrs['id']}")
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key].strip())


def main():
    errors = []
    documents = {p: Document(p.read_text(encoding="utf-8")) for p in ROOT.glob("*.html")}
    for path, doc in documents.items():
        errors.extend(f"{path.name}: {error}" for error in doc.errors)
        for link in doc.links:
            url = urlsplit(link)
            if url.scheme or url.netloc or link == "#":
                continue
            if url.path.startswith("/"):
                errors.append(f"{path.name}: root-relative link breaks project hosting: {link}")
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.is_file():
                errors.append(f"{path.name}: missing local target: {link}")
            elif url.fragment and target in documents and url.fragment not in documents[target].ids:
                errors.append(f"{path.name}: missing anchor: {link}")
    if (ROOT / "js/components.js").read_text(encoding="utf-8") != generated_components():
        errors.append("Shared components drifted; run python scripts/sync_components.py")
    for path in (ROOT / "js").glob("*.js"):
        result = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        if result.returncode:
            errors.append(result.stderr)
    for path in documents:
        for index, script in enumerate(re.findall(r"<script(?:\s[^>]*)?>([\s\S]*?)</script>", path.read_text(encoding="utf-8"))):
            if script.strip():
                result = subprocess.run(["node", "--check"], input=script, capture_output=True, text=True)
                if result.returncode:
                    errors.append(f"{path.name} inline script {index}: {result.stderr}")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"PASS: {len(documents)} HTML files; local links, anchors, shared components, and JavaScript syntax.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
