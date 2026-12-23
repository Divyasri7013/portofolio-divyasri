from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.error import URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen


PROJECTS = [
    ("AI Smart Emergency Communication System", "https://emergency-r77c.vercel.app/"),
    ("AI Career Guidance", "https://ai-carrer-ashen.vercel.app/"),
    ("Spend Wise - Expense Tracker", "https://expense-tracker-ochre-beta-94.vercel.app/"),
    ("Weather API Application", "https://weather-api-smoky-three.vercel.app/"),
    ("Memory Card Game", "https://memory-card-game-xi.vercel.app/"),
    ("Agriculture Information Website", "https://agriculture-dun.vercel.app/"),
]
MAX_BUNDLES = 5
MAX_BUNDLE_BYTES = 2 * 1024 * 1024
SIGNATURES = (
    "data-reactroot",
    "react-dom",
    "__REACT_DEVTOOLS_GLOBAL_HOOK__",
    "_next/static",
    "createroot",
    "jsx-runtime",
)


class ScriptSources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []
        self.root_id = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag.lower() == "script" and attributes.get("src"):
            self.sources.append(attributes["src"])
        if attributes.get("id", "").lower() == "root":
            self.root_id = True


def fetch(url, limit):
    request = Request(url, headers={"User-Agent": "PortfolioReactDetector/1.0"})
    with urlopen(request, timeout=15) as response:
        return response.geturl(), response.read(limit)


def origin(url):
    parts = urlsplit(url)
    return parts.scheme.lower(), parts.netloc.lower()


def inspect_project(title, url):
    evidence = []
    detected = False
    try:
        final_url, html_bytes = fetch(url, 4 * 1024 * 1024)
    except Exception as error:
        return False, [f"HTML unavailable: {type(error).__name__}: {error}"]

    html = html_bytes.decode("utf-8", "ignore")
    parser = ScriptSources()
    parser.feed(html)
    if "data-reactroot" in html.lower():
        evidence.append("data-reactroot in HTML")
        detected = True
    if "react-dom" in html.lower():
        evidence.append("react-dom in HTML")
        detected = True
    if "__react_devtools_global_hook__" in html.lower():
        evidence.append("React DevTools hook in HTML")
        detected = True
    if "_next/static" in html.lower():
        evidence.append("Next.js static bundle path")
        detected = True

    same_origin_scripts = []
    for source in parser.sources:
        resolved = urljoin(final_url, source)
        if origin(resolved) == origin(final_url) and resolved not in same_origin_scripts:
            same_origin_scripts.append(resolved)
        if len(same_origin_scripts) == MAX_BUNDLES:
            break

    bundle_found = False
    for script_url in same_origin_scripts:
        try:
            _, bundle_bytes = fetch(script_url, MAX_BUNDLE_BYTES)
            bundle_found = True
            bundle = bundle_bytes.decode("utf-8", "ignore").lower()
            if "data-reactroot" in bundle:
                evidence.append("data-reactroot in bundle")
                detected = True
            for signature in SIGNATURES[1:]:
                if signature in bundle:
                    label = "Next.js static bundle path" if signature == "_next/static" else signature
                    if label not in evidence:
                        evidence.append(label)
                    detected = True
        except Exception as error:
            evidence.append(f"bundle unavailable ({urlsplit(script_url).path}): {type(error).__name__}")

    if parser.root_id and bundle_found:
        evidence.append('id="root" with same-origin bundle')
        detected = True
    return detected, evidence or ["No React signatures found"]


def update_seed(detected_titles):
    seed_path = Path(__file__).resolve().parents[1] / "seed.py"
    content = seed_path.read_text(encoding="utf-8")
    replacement = "REACT_PROJECTS_DETECTED = " + repr(detected_titles)
    updated, count = re.subn(r"(?m)^REACT_PROJECTS_DETECTED = \[[^\]]*\]", replacement, content, count=1)
    if count != 1:
        raise RuntimeError("Could not locate REACT_PROJECTS_DETECTED in seed.py")
    seed_path.write_text(updated, encoding="utf-8")


def main():
    results = []
    detected = []
    for title, url in PROJECTS:
        is_react, evidence = inspect_project(title, url)
        if is_react:
            detected.append(title)
        results.append((title, "Yes" if is_react else "No", "; ".join(evidence)))

    update_seed(detected)
    widths = (max(len("Project"), *(len(row[0]) for row in results)), 6)
    print(f"{'Project':<{widths[0]}}  React  Evidence")
    print(f"{'-' * widths[0]}  ------  --------")
    for title, result, evidence in results:
        print(f"{title:<{widths[0]}}  {result:<6}  {evidence}")
    print(f"\nUpdated seed.py with {len(detected)} detected React project(s).")


if __name__ == "__main__":
    main()
