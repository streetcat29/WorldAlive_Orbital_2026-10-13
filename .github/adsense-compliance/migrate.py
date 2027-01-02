#!/usr/bin/env python3
"""Offline, fail-closed AdSense preparation and static privacy regression check.

No network, consent simulation, account changes, or ad serving. Run from a
repository checkout. --apply is an explicit opt-in to editing working files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path

PUBLISHER = b"pub-5319148883611867"
ADS_TXT = b"google.com, " + PUBLISHER + b", DIRECT, f08c47fec0942fa0"
# Remove only the known empty AdSense loader, optionally preceded by its
# original comment. Other scripts and inline content are left byte-for-byte.
AD_BOOTSTRAP = re.compile(
    rb'(?:<!-- Google AdSense\. Publisher: ca-pub-[0-9]+\s*'
    rb'Requires /ads\.txt at the domain root AND a Google-certified CMP for EEA traffic\.\s*-->\s*)?'
    rb'<script\b(?=[^>]*\bsrc\s*=\s*["\']https://pagead2\.googlesyndication\.com/'
    rb'pagead/js/adsbygoogle\.js(?:\?[^"\']*)?["\'])[^>]*>\s*</script\s*>',
    re.I,
)
AD_MARKER = re.compile(
    rb'pagead2\.googlesyndication\.com|adsbygoogle|fundingchoicesmessages\.google\.com|'
    rb'googleads\.g\.doubleclick\.net|securepubads\.g\.doubleclick\.net|'
    rb'googletagservices\.com/tag|googlesyndication\.com/pagead', re.I
)
GA_LOADER = re.compile(
    rb'googletagmanager\.com/(?:gtag/js|gtm\.js)|google-analytics\.com/(?:analytics\.js|g/collect)',
    re.I,
)
ATTESTATION = re.compile(rb'data-wa-page\s*=\s*["\']([^"\']+)["\']', re.I)
VERSION = re.compile(rb'(privacy-consent\.js\?v=)[a-f0-9]{12}(?=["\'])', re.I)
META = b'<meta name="google-adsense-account" content="ca-' + PUBLISHER + b'">'
SOURCES = ("https://support.google.com/adsense/answer/12131223",
           "https://support.google.com/adsense/answer/14660912",
           "https://support.google.com/adsense/answer/13554116")
ABOUT = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>About World Alive | Population, perspective and your story</title>
<meta name="description" content="What World Alive offers, who operates it, how we explain population data, and how to report corrections.">
<link rel="canonical" href="https://www.theworldalive.com/about/">
<link rel="stylesheet" href="/experience.css?v=a60d6ea5d4fd">
<link rel="stylesheet" href="/quality.css?v=2c82d40dbd8e">
<link rel="stylesheet" href="/privacy-consent.css?v=c4038f58653c">
<script src="/privacy-consent.js?v=VERSION" defer></script>
</head><body class="wa-document">
<a class="wa-skip" href="#content">Skip to content</a>
<header><a href="/">WORLD ALIVE</a><nav aria-label="Main"><a href="/countries/">Countries</a><a href="/cities/">Cities</a><a href="/learn/">Learn</a></nav></header>
<main id="content"><h1>About World Alive</h1>
<p>World Alive is an independent population-exploration web project. Its purpose is to make the numbers behind our changing world easier to explore and understand, whether you are comparing places, looking at history, or learning about population data.</p>
<h2>Explore with context</h2>
<p>The map, country and city pages, rankings, comparisons and educational tools combine public datasets with calculations and explanatory context. Moving population counters are modelled estimates, not direct observations of births or deaths or an official live census. Population figures may use different years, geographic definitions and sources.</p>
<ul><li><a href="/methodology/">Sources, definitions and calculations</a> explains the underlying data and limitations.</li><li><a href="/learn/">Learning guides</a> give worked examples and reader exercises.</li><li><a href="/editorial/">Editorial standards</a> describes how content is drafted and reviewed, including AI assistance.</li></ul>
<h2>Independence and corrections</h2>
<p>World Alive is not an official statistics agency and does not claim endorsement by its data providers or Google. We welcome evidence-based corrections. Please send the page address, disputed figure, geographical definition, reference year and a reliable source through our <a href="/contact/">contact page</a> or see <a href="/corrections/">how to report a correction</a>.</p>
<h2>Privacy and funding</h2>
<p>Personal experiences are designed to work locally in the browser. The <a href="/privacy/">privacy policy</a> explains optional measurement, local storage, sharing and how to withdraw consent. Advertising is not enabled in this version. Any future advertising must not compromise data accuracy, user choice or personal experiences.</p>
<p>Contact: <a href="mailto:theworldalivecom@gmail.com">theworldalivecom@gmail.com</a>.</p>
</main><footer><nav aria-label="Site information"><a href="/methodology/">Sources &amp; methods</a> · <a href="/privacy/">Privacy</a> · <a href="/editorial/">Editorial standards</a> · <a href="/updates/">Review log</a> · <a href="/contact/">Contact</a></nav></footer>
</body></html>
"""


def replace_expected(data: bytes, old: bytes, new: bytes, label: str) -> bytes:
    if data.count(old) == 1:
        return data.replace(old, new, 1)
    if old not in data and new in data:
        return data
    raise ValueError(f"{label}: expected exactly one original or already-updated fragment")


def update_analytics(data: bytes) -> bytes:
    replacements = [
        ("Only installer-attested, input-free /about/ and /methodology/ are eligible.",
         "Only installer-attested, input-free /methodology/ is eligible."),
        ("    '/about/': ['about', 'About World Alive'],\n", ""),
        ("analytics allowed on the two eligible editorial pages only.",
         "analytics allowed on the eligible Sources & methods page only."),
        ("Allow Google Analytics cookies on About and Sources & methods only?",
         "Allow Google Analytics cookies on the Sources & methods page only?"),
        ("Nonmodal footer prompt only on the two eligible pages", "Nonmodal footer prompt only on the eligible page"),
    ]
    for old, new in replacements:
        if not new:
            if data.count(old.encode()) > 1:
                raise ValueError("unexpected duplicate About analytics route")
            data = data.replace(old.encode(), b"", 1)
        else:
            data = replace_expected(data, old.encode(), new.encode(), "privacy-consent.js")
    return data


def update_privacy(data: bytes) -> bytes:
    replacements = [
        ("restricted to the input-free About and Sources &amp; methods pages, after explicit opt-in.",
         "restricted to the input-free Sources &amp; methods page, after explicit opt-in. The About page is not measured."),
        ("Only the reviewed, input-free <code>/about/</code> and <code>/methodology/</code> documents qualify.",
         "Only the reviewed, input-free <code>/methodology/</code> document qualifies."),
        ("Limiting analytics to two static, input-free pages avoids loading that library beside personal experiences",
         "Limiting analytics to one static, input-free page avoids loading that library beside personal experiences"),
        ("<h2>Advertising is not enabled</h2><p>No AdSense or advertising tags are introduced. This local analytics preference UI is <strong>not a Google-certified CMP</strong> and is not sufficient for AdSense advertising consent. Advertising must stay off until the owner implements an appropriate Google-certified CMP, configures the account and consent requirements, and verifies the resulting behavior. Analytics consent is not advertising consent.</p>",
         "<h2>Advertising is not enabled</h2><p>This version does not load AdSense advertising scripts or an advertising consent message. The public <a href=\"/ads.txt\">ads.txt</a> file and an ownership-verification meta tag identify our publisher account; neither runs advertising code. We have configured a Google consent message in the publisher account, but publishing that message there does not establish that it works on this website. The local analytics preference UI is <strong>not a Google-certified advertising CMP</strong>. Analytics consent is not advertising consent.</p><p>Advertising will remain disabled until the site is approved, an appropriate certified advertising CMP is verified in the intended visitor regions, and the privacy disclosures accurately describe the actual behavior. Personal birthday, life atlas, story, game, quiz and embedded experiences will remain excluded from our advertising integration. See <a href=\"https://policies.google.com/technologies/partner-sites\">how Google uses information from partner sites</a> for general background.</p>"),
    ]
    for old, new in replacements:
        data = replace_expected(data, old.encode(), new.encode(), "privacy/index.html")
    return data


def update_log(data: bytes) -> bytes:
    marker = b'<article><h2>12 October 2026'
    entry = (
        '<article><h2>2 January 2027 · advertising and privacy review</h2>'
        '<p>This entry records a code-level review, not an endorsement or an AdSense approval. '
        'Executable advertising tags were removed from the reviewed site files; publisher verification '
        'was retained. The About page was restored and optional analytics remains limited to the '
        'reviewed Sources &amp; methods page. Account-side CMP configuration must still be validated '
        'before advertising can be enabled. Deployment and production browser checks are separate steps.</p></article>'
    ).encode()
    if entry in data:
        return data
    if data.count(marker) != 1:
        raise ValueError("updates/index.html: original historical entry not found")
    return data.replace(marker, entry + marker, 1)


def files(root: Path):
    for directory, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in {".git", ".github", "node_modules", "__pycache__"})
        for name in sorted(names):
            p = Path(directory) / name
            if not p.is_symlink() and p.suffix.lower() in {".html", ".htm", ".js", ".mjs", ".css"}:
                yield p


def check(root: Path) -> dict:
    by_group = Counter()
    unexpected = []
    eligible = []
    total = 0
    for p in files(root):
        data = p.read_bytes()
        rel = p.relative_to(root).as_posix()
        total += 1
        if p.suffix.lower() in {".html", ".htm"}:
            group = rel.split("/")[0] if "/" in rel else "(root)"
            by_group[group] += 1
            if ATTESTATION.search(data):
                eligible.append(rel)
        if AD_MARKER.search(data):
            unexpected.append(f"advertising marker: {rel}")
        if GA_LOADER.search(data) and rel != "privacy-consent.js":
            unexpected.append(f"unexpected analytics loader: {rel}")
    if sorted(eligible) != ["methodology/index.html"]:
        unexpected.append(f"unexpected analytics-attested pages: {eligible}")
    if ADS_TXT not in (root / "ads.txt").read_bytes().splitlines():
        unexpected.append("expected publisher line missing from ads.txt")
    if META not in (root / "index.html").read_bytes():
        unexpected.append("homepage ownership verification meta tag missing")
    if not (root / "about/index.html").is_file():
        unexpected.append("About route missing")
    if b"https://www.theworldalive.com/about/" not in (root / "sitemap.xml").read_bytes():
        unexpected.append("About route absent from sitemap")
    if b"Advertising is not enabled" not in (root / "privacy/index.html").read_bytes():
        unexpected.append("privacy advertising disclosure missing")
    return {
        "mode": "static code check; no browser, live site, or Google account validation",
        "scanned_text_files": total,
        "html_pages": sum(by_group.values()),
        "html_by_top_level": dict(sorted(by_group.items())),
        "analytics_attested_pages": sorted(eligible),
        "unexpected_markers_or_failures": unexpected,
        "passed": not unexpected,
    }


def apply(root: Path) -> dict:
    removed = Counter()
    changed = set()
    privacy_js = root / "privacy-consent.js"
    original_js = privacy_js.read_bytes()
    new_js = update_analytics(original_js)
    if new_js != original_js:
        privacy_js.write_bytes(new_js)
        changed.add("privacy-consent.js")
    version = hashlib.sha256(new_js).hexdigest()[:12].encode()
    for p in files(root):
        if p.suffix.lower() not in {".html", ".htm"}:
            continue
        rel = p.relative_to(root).as_posix()
        original = p.read_bytes()
        data, n = AD_BOOTSTRAP.subn(b"", original)
        if n:
            removed[rel.split("/")[0] if "/" in rel else "(root)"] += n
        data = VERSION.sub(lambda m: m.group(1) + version, data)
        if rel == "privacy/index.html":
            data = update_privacy(data)
        elif rel == "updates/index.html":
            data = update_log(data)
        elif rel == "index.html" and META not in data:
            if data.lower().count(b"</head>") != 1:
                raise ValueError("homepage head is ambiguous")
            data = re.sub(rb"</head>", lambda _: META + b"\n</head>", data, count=1, flags=re.I)
        if data != original:
            p.write_bytes(data)
            changed.add(rel)
    about = root / "about/index.html"
    if not about.exists():
        about.parent.mkdir(parents=True, exist_ok=True)
        about.write_bytes(ABOUT.encode().replace(b"privacy-consent.js?v=VERSION", b"privacy-consent.js?v=" + version))
        changed.add("about/index.html")
    result = check(root)
    result.update({
        "ad_loaders_removed": sum(removed.values()),
        "ad_loaders_removed_by_top_level": dict(sorted(removed.items())),
        "working_files_changed": len(changed),
        "privacy_script_version": version.decode(),
        "verification": "ads.txt retained; non-executing homepage meta tag; no active ad code",
        "official_reference_urls": SOURCES,
    })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--check", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    result = apply(root) if args.apply else check(root)
    output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output, encoding="utf-8")
    print(output, end="")
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
