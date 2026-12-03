"""Refresh the site's Google Scholar snapshot from the public author profile."""

import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from serpapi_source import fetch_profile as fetch_api_profile


DATA = Path(__file__).resolve().parents[1] / "data"
SNAPSHOT = DATA / "scholar_snapshot.json"


def count(text):
    if not re.fullmatch(r"[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+", text):
        raise ValueError("Invalid Scholar citation count")
    return int(text.replace(",", ""))


def parse_profile(html):
    page = BeautifulSoup(html, "html.parser")
    if page.select_one("#gsc_prf_in") is None:
        if page.select_one("#gs_captcha_f, #captcha-form, .g-recaptcha, iframe[src*='recaptcha']"):
            raise ValueError("Google Scholar returned a verification challenge instead of the profile")
        title = page.title.get_text(" ", strip=True)[:100] if page.title else "(untitled)"
        raise ValueError(f"Author profile missing from response (page title: {title!r})")
    more = page.select_one("#gsc_bpf_more")
    if more is None:
        raise ValueError("Scholar profile is missing its article pagination control")
    if not more.has_attr("disabled"):
        raise ValueError("Additional Scholar result pages remain; use the paginated API provider")

    labels = {"Citations": "citations", "h-index": "h_index", "i10-index": "i10_index"}
    metrics = {}
    for row in page.select("#gsc_rsb_st tbody tr"):
        label = row.select_one(".gsc_rsb_sc1")
        value = row.select_one(".gsc_rsb_std")
        if label and value and label.get_text(strip=True) in labels:
            metrics[labels[label.get_text(strip=True)]] = count(value.get_text(strip=True))
    if set(metrics) != set(labels.values()):
        raise ValueError("Missing lifetime Scholar metrics")

    articles = []
    for row in page.select("#gsc_a_b > tr"):
        title = row.select_one("a.gsc_a_at[href]")
        cited = row.select_one("a.gsc_a_ac")
        if title is None or cited is None:
            raise ValueError("Incomplete Scholar article row")
        params = parse_qs(urlsplit(title["href"]).query)
        article_id = params.get("citation_for_view", [""])[0]
        number = cited.get_text(strip=True)
        # Scholar renders an empty, unlinked citation cell for an uncited paper.
        citations = 0 if not number and not cited.get("href") else count(number)
        articles.append((article_id, title.get_text(" ", strip=True), citations))

    span = page.select_one("#gsc_a_nn")
    if span is None or not re.fullmatch(
        rf"(?:Articles\s+)?1\s*[-–]\s*{len(articles)}", span.get_text(strip=True)
    ):
        raise ValueError("Article rows do not match the range reported by Scholar")
    return metrics, articles


def fetch_profile(author_id):
    query = urlencode({"user": author_id, "hl": "en", "pagesize": 100})
    request = Request("https://scholar.google.com/citations?" + query,
                      headers={"User-Agent": "Academic-Homepage/1.0 (+https://guyuanjie.com/)"})
    try:
        with urlopen(request, timeout=30) as response:
            return parse_profile(response.read().decode("utf-8"))
    except (OSError, HTTPException, ValueError) as error:
        api_key = os.environ.get("SERPAPI_KEY")
        if not api_key:
            raise
        print(f"Public profile unavailable ({error}); trying configured SerpApi.", file=sys.stderr)
        return fetch_api_profile(author_id, api_key)


def title_key(title):
    folded = unicodedata.normalize("NFKC", title).casefold()
    return "".join(ch for ch in folded if ch.isalnum() or ch == "+")


def make_snapshot(previous, papers, author_id, metrics, articles):
    by_id = {}
    by_title = defaultdict(list)
    for article_id, title, citations in articles:
        if not re.fullmatch(re.escape(author_id) + r":[\w-]+", article_id) or article_id in by_id:
            raise ValueError("Unexpected profile ID or duplicate article in Scholar results")
        if not title_key(title):
            raise ValueError("Empty Scholar title")
        by_id[article_id] = citations
        by_title[title_key(title)].append(article_id)

    local_titles = Counter(title_key(p["title"]) for p in papers)
    saved_ids = previous.get("article_ids", {})
    items = {}
    matched_ids = {}
    for paper in papers:
        doi = paper["doi"].lower()
        article_id = saved_ids.get(doi)
        if article_id not in by_id:
            key = title_key(paper["title"])
            candidates = by_title.get(key, [])
            if local_titles[key] != 1 or len(candidates) != 1:
                continue
            article_id = candidates[0]
        matched_ids[doi] = article_id
        items[doi] = by_id[article_id]

    if not any(n is not None for n in items.values()):
        raise ValueError("No site publications matched usable Scholar counts")
    if len(set(matched_ids.values())) != len(matched_ids):
        raise ValueError("More than one local DOI matched the same Scholar article")
    return {
        "profile": previous["profile"],
        "updated_at": datetime.now(timezone.utc).date().isoformat(),
        **metrics,
        "items": items,
        "article_ids": matched_ids,
    }


def main():
    previous = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    papers = json.loads((DATA / "publications.json").read_text(encoding="utf-8"))
    author_id = parse_qs(urlsplit(previous["profile"]).query)["user"][0]
    metrics, articles = fetch_profile(author_id)
    snapshot = make_snapshot(previous, papers, author_id, metrics, articles)
    payload = json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n"
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=DATA, delete=False) as staged:
        staged.write(payload)
    os.replace(staged.name, SNAPSHOT)
    print(f"Refreshed {len(snapshot['items'])}/{len(papers)} site papers; "
          f"{metrics['citations']} citations across the Scholar profile.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, HTTPException, ValueError, KeyError) as error:
        sys.exit(f"Could not refresh Scholar snapshot: {error}")
