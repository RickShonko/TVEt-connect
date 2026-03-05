import re
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (X11; Ubuntu; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome Safari"

def _clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text

def fetch_job_page(url: str, timeout: int = 12) -> str:
    """Fetch HTML for a public page. Some sites may block this."""
    r = requests.get(url, headers={"User-Agent": UA}, timeout=timeout)
    r.raise_for_status()
    return r.text

def extract_job_fields_from_html(html: str) -> dict:
    """
    Extract best-effort fields using OpenGraph/meta + page text.
    Works well on many public job pages; may be limited for LinkedIn.
    """
    soup = BeautifulSoup(html, "html.parser")

    def meta(prop=None, name=None):
        tag = None
        if prop:
            tag = soup.find("meta", property=prop)
        if not tag and name:
            tag = soup.find("meta", attrs={"name": name})
        return tag.get("content") if tag and tag.get("content") else ""

    title = meta(prop="og:title") or meta(name="title") or (soup.title.string if soup.title else "")
    desc = meta(prop="og:description") or meta(name="description")

    # Try common patterns for job detail content
    main_text = ""
    main = soup.find("main") or soup.find("article") or soup.find("div", {"id": "job-description"}) or soup.find("section")
    if main:
        main_text = main.get_text(" ", strip=True)

    # If desc is short, use main_text as description
    description = desc if len(_clean(desc)) >= 120 else _clean(main_text)

    # crude heuristics for company/location
    company = ""
    location = ""

    # Sometimes title is like "Role at Company"
    if " at " in title and not company:
        parts = title.split(" at ", 1)
        title = parts[0]
        company = parts[1]

    return {
        "title": _clean(title),
        "company": _clean(company),
        "location": _clean(location),
        "description": _clean(description),
    }