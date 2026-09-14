#!/usr/bin/env python3
"""Generate crawlable language pages from the locale JSON files.

The root ``index.html`` is both the Turkish output and the structural template.
Elements marked with ``data-i18n`` / ``data-i18n-attr`` are replaced from the
locale files. Generated HTML is committed so the deployed site stays static.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html as html_lib
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "index.html"
BASE_URL = "https://mfurkanpazar.com"
LANGUAGES = {
    "tr": {
        "output": SOURCE,
        "url": f"{BASE_URL}/",
        "og_locale": "tr_TR",
    },
    "ru": {
        "output": ROOT / "ru" / "index.html",
        "url": f"{BASE_URL}/ru/",
        "og_locale": "ru_RU",
    },
    "en": {
        "output": ROOT / "en" / "index.html",
        "url": f"{BASE_URL}/en/",
        "og_locale": "en_US",
    },
}


def flatten(value: dict[str, Any], prefix: str = "") -> dict[str, str]:
    result: dict[str, str] = {}
    for key, child in value.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(child, dict):
            result.update(flatten(child, path))
        elif isinstance(child, str):
            result[path] = child
    return result


def load_locale(language: str) -> tuple[dict[str, Any], dict[str, str]]:
    path = ROOT / "locales" / f"{language}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return data, flatten(data)


def replace_text_nodes(document: str, translations: dict[str, str]) -> str:
    pattern = re.compile(
        r'(<(?P<tag>[a-zA-Z][a-zA-Z0-9]*)\b[^>]*\bdata-i18n="(?P<key>[^"]+)"[^>]*>)'
        r".*?"
        r"(</(?P=tag)>)",
        re.DOTALL,
    )

    def replace(match: re.Match[str]) -> str:
        key = match.group("key")
        if key not in translations:
            raise KeyError(f"HTML references missing locale key: {key}")
        value = html_lib.escape(translations[key], quote=False)
        return f"{match.group(1)}{value}{match.group(4)}"

    return pattern.sub(replace, document)


def set_attribute(tag: str, attribute: str, value: str) -> str:
    escaped = html_lib.escape(value, quote=True)
    attr_pattern = re.compile(rf'(\s{re.escape(attribute)}=")[^"]*(")')
    if attr_pattern.search(tag):
        return attr_pattern.sub(rf"\g<1>{escaped}\g<2>", tag, count=1)
    return tag[:-1] + f' {attribute}="{escaped}">'


def replace_translated_attributes(document: str, translations: dict[str, str]) -> str:
    tag_pattern = re.compile(r'<[^>]+\bdata-i18n-attr="(?P<spec>[^"]+)"[^>]*>')

    def replace(match: re.Match[str]) -> str:
        tag = match.group(0)
        for pair in match.group("spec").split(";"):
            attribute, separator, key = pair.partition(":")
            if not separator:
                raise ValueError(f"Invalid data-i18n-attr pair: {pair}")
            attribute = attribute.strip()
            key = key.strip()
            if key not in translations:
                raise KeyError(f"HTML references missing locale key: {key}")
            tag = set_attribute(tag, attribute, translations[key])
        return tag

    return tag_pattern.sub(replace, document)


def replace_id_attribute(document: str, element_id: str, attribute: str, value: str) -> str:
    pattern = re.compile(rf'<[^>]+\bid="{re.escape(element_id)}"[^>]*>')
    matches = list(pattern.finditer(document))
    if len(matches) != 1:
        raise ValueError(f"Expected one #{element_id} element, found {len(matches)}")
    tag = set_attribute(matches[0].group(0), attribute, value)
    return document[: matches[0].start()] + tag + document[matches[0].end() :]


def set_active_language(document: str, language: str) -> str:
    pattern = re.compile(r'<a\b[^>]*\bdata-lang="(?P<lang>tr|ru|en)"[^>]*>')

    def replace(match: re.Match[str]) -> str:
        current = "page" if match.group("lang") == language else "false"
        return set_attribute(match.group(0), "aria-current", current)

    return pattern.sub(replace, document)


def structured_data(
    language: str,
    canonical_url: str,
    locale: dict[str, Any],
    modified: str,
) -> str:
    questions = []
    for index in range(1, 7):
        questions.append(
            {
                "@type": "Question",
                "name": locale["faq"][f"q{index}"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": locale["faq"][f"a{index}"],
                },
            }
        )

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Dentist",
                "@id": f"{BASE_URL}/#practice",
                "name": "Dt. Muhammed Furkan Pazar",
                "alternateName": [
                    "Diş Hekimi Muhammed Furkan Pazar",
                    "Стоматолог Мухаммед Фуркан Пазар",
                ],
                "url": f"{BASE_URL}/",
                "image": f"{BASE_URL}/assets/photos/hekim.webp",
                "telephone": "+905550514455",
                "email": "info@mfurkanpazar.com",
                "foundingDate": "2025",
                "medicalSpecialty": "https://schema.org/Dentistry",
                "hasMap": "https://maps.app.goo.gl/Kw6MkW7ue3kJLfRP6",
                "sameAs": [
                    "https://yandex.com.tr/maps/org/dis_hekimi_muhammed_furkan_pazar/19489675835/",
                    "https://maps.app.goo.gl/Kw6MkW7ue3kJLfRP6",
                ],
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "Taşucu Mahallesi, Fevzi Paşa Sokak, No: 22A/A",
                    "addressLocality": "Silifke",
                    "addressRegion": "Mersin",
                    "addressCountry": "TR",
                },
                "geo": {
                    "@type": "GeoCoordinates",
                    "latitude": 36.3225981,
                    "longitude": 33.8816941,
                },
                "areaServed": [
                    {"@type": "City", "name": "Silifke"},
                    {"@type": "Place", "name": "Taşucu"},
                ],
                "openingHoursSpecification": [
                    {
                        "@type": "OpeningHoursSpecification",
                        "dayOfWeek": [
                            "Monday",
                            "Tuesday",
                            "Wednesday",
                            "Thursday",
                            "Saturday",
                            "Sunday",
                        ],
                        "opens": "10:00",
                        "closes": "20:00",
                    }
                ],
                "contactPoint": {
                    "@type": "ContactPoint",
                    "contactType": "patient enquiries",
                    "telephone": "+905550514455",
                    "availableLanguage": ["Turkish", "Russian", "English"],
                },
                "founder": {"@id": f"{BASE_URL}/#dentist"},
            },
            {
                "@type": "Person",
                "@id": f"{BASE_URL}/#dentist",
                "name": "Muhammed Furkan Pazar",
                "honorificPrefix": "Dt.",
                "jobTitle": locale["doctor"]["role"],
                "image": f"{BASE_URL}/assets/photos/hekim.webp",
                "url": canonical_url,
                "knowsLanguage": ["Turkish", "Russian", "English"],
                "worksFor": {"@id": f"{BASE_URL}/#practice"},
            },
            {
                "@type": "WebSite",
                "@id": f"{BASE_URL}/#website",
                "url": f"{BASE_URL}/",
                "name": "Dt. Muhammed Furkan Pazar",
                "publisher": {"@id": f"{BASE_URL}/#practice"},
                "inLanguage": ["tr", "ru", "en"],
            },
            {
                "@type": ["WebPage", "FAQPage"],
                "@id": f"{canonical_url}#webpage",
                "url": canonical_url,
                "name": locale["meta"]["title"],
                "description": locale["meta"]["description"],
                "dateModified": modified,
                "inLanguage": language,
                "isPartOf": {"@id": f"{BASE_URL}/#website"},
                "about": {"@id": f"{BASE_URL}/#practice"},
                "mainEntity": questions,
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def validate_rendered(document: str, language: str, canonical_url: str) -> None:
    expected = {
        "html_lang": f'<html lang="{language}"',
        "canonical": f'<link id="canonical" rel="canonical" href="{canonical_url}">',
        "active_language": f'data-lang="{language}" aria-current="page"',
    }
    for label, marker in expected.items():
        if marker not in document:
            raise ValueError(f"Rendered {language} page is missing {label}: {marker}")

    empty_i18n = re.search(r'data-i18n="[^"]+">\s*</', document)
    if empty_i18n:
        raise ValueError(f"Rendered {language} page contains an empty translation")

    script_match = re.search(
        r'<script\s+type="application/ld\+json"\s+id="structured-data">(.*?)</script>',
        document,
        re.DOTALL,
    )
    if not script_match:
        raise ValueError(f"Rendered {language} page has no structured data")
    ld_json = script_match.group(1)
    json.loads(ld_json.replace("<\\/", "</"))

    digest = base64.b64encode(hashlib.sha256(ld_json.encode("utf-8")).digest()).decode("ascii")
    if f"'sha256-{digest}'" not in document:
        raise ValueError(f"Rendered {language} page has an invalid CSP hash")


def render(source: str, language: str, locale: dict[str, Any], modified: str) -> str:
    config = LANGUAGES[language]
    translations = flatten(locale)

    document = replace_text_nodes(source, translations)
    document = replace_translated_attributes(document, translations)
    document = re.sub(r'<html\s+lang="[^"]+"', f'<html lang="{language}"', document, count=1)
    document = replace_id_attribute(document, "canonical", "href", config["url"])
    document = replace_id_attribute(document, "og-url", "content", config["url"])
    document = replace_id_attribute(document, "og-locale", "content", config["og_locale"])
    alternate_og_locales = [
        item["og_locale"] for code, item in LANGUAGES.items() if code != language
    ]
    document = replace_id_attribute(
        document, "og-locale-alt-1", "content", alternate_og_locales[0]
    )
    document = replace_id_attribute(
        document, "og-locale-alt-2", "content", alternate_og_locales[1]
    )
    map_url = (
        "https://www.google.com/maps?q=Di%C5%9F+Hekimi+Muhammed+Furkan+PAZAR,"
        f"+Ta%C5%9Fucu,+Silifke&ll=36.3225981,33.8816941&z=16&output=embed&hl={language}"
    )
    document = replace_id_attribute(document, "map-frame", "src", map_url)
    document = set_active_language(document, language)

    display_date = date.fromisoformat(modified).strftime("%d.%m.%Y")
    document = replace_id_attribute(document, "last-updated", "datetime", modified)
    document = re.sub(
        r'(<time\b[^>]*\bid="last-updated"[^>]*>).*?(</time>)',
        rf"\g<1>{display_date}\g<2>",
        document,
        count=1,
        flags=re.DOTALL,
    )

    ld_json = structured_data(language, config["url"], locale, modified)
    script_pattern = re.compile(
        r'(<script\s+type="application/ld\+json"\s+id="structured-data">).*?(</script>)',
        re.DOTALL,
    )
    document, count = script_pattern.subn(rf"\g<1>{ld_json}\g<2>", document, count=1)
    if count != 1:
        raise ValueError("Could not find #structured-data script")

    digest = base64.b64encode(hashlib.sha256(ld_json.encode("utf-8")).digest()).decode("ascii")
    document, count = re.subn(
        r"script-src 'self'(?: 'sha256-[^']+')*",
        f"script-src 'self' 'sha256-{digest}'",
        document,
        count=1,
    )
    if count != 1:
        raise ValueError("Could not update the CSP script hash")
    validate_rendered(document, language, config["url"])
    return document


def sitemap(modified: str) -> str:
    alternates = [
        ("tr", f"{BASE_URL}/"),
        ("ru", f"{BASE_URL}/ru/"),
        ("en", f"{BASE_URL}/en/"),
        ("x-default", f"{BASE_URL}/"),
    ]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for config in LANGUAGES.values():
        lines.append("  <url>")
        lines.append(f"    <loc>{xml_escape(config['url'])}</loc>")
        lines.append(f"    <lastmod>{modified}</lastmod>")
        for lang, url in alternates:
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{xml_escape(url)}" />'
            )
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    parser.add_argument(
        "--date",
        help="content update date in YYYY-MM-DD format (generation default: today)",
    )
    args = parser.parse_args()

    source = SOURCE.read_text(encoding="utf-8")
    if args.date:
        modified = args.date
    elif args.check:
        match = re.search(r'<time\b[^>]*\bid="last-updated"[^>]*\bdatetime="([^"]+)"', source)
        if not match:
            raise ValueError("Could not read the current #last-updated date")
        modified = match.group(1)
    else:
        modified = date.today().isoformat()
    date.fromisoformat(modified)

    outputs: dict[Path, str] = {}
    for language, config in LANGUAGES.items():
        locale, _ = load_locale(language)
        outputs[config["output"]] = render(source, language, locale, modified)
    outputs[ROOT / "sitemap.xml"] = sitemap(modified)

    if args.check:
        stale = []
        for path, expected in outputs.items():
            actual = path.read_text(encoding="utf-8") if path.exists() else None
            if actual != expected:
                stale.append(path.relative_to(ROOT).as_posix())
        if stale:
            print("Stale generated files: " + ", ".join(stale), file=sys.stderr)
            return 1
        print("OK: generated language pages and sitemap are current.")
        return 0

    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(path.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
