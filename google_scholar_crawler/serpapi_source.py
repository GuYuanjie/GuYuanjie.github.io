"""Optional server-side reader for SerpApi's Google Scholar author endpoint."""

import json
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen


def _request_page(author_id, api_key, start):
    params = {"engine": "google_scholar_author", "author_id": author_id,
              "hl": "en", "num": 100, "start": start, "api_key": api_key}
    request = Request("https://serpapi.com/search.json?" + urlencode(params),
                      headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=45) as response:
            page = json.load(response)
    except HTTPError as exc:
        raise ValueError(f"SerpApi returned HTTP {exc.code}.") from None
    except (OSError, HTTPException, ValueError):
        raise ValueError("SerpApi request failed or returned invalid JSON.") from None
    if (not isinstance(page, dict) or page.get("error")
            or page.get("search_metadata", {}).get("status") != "Success"
            or page.get("search_parameters", {}).get("author_id") != author_id):
        raise ValueError("SerpApi did not return a successful result for this profile.")
    return page


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("SerpApi returned an invalid citation metric.")
    return value


def _metrics(page):
    fields = {"citations", "h_index", "i10_index"}
    totals = {}
    for row in page["cited_by"]["table"]:
        for key in fields.intersection(row):
            if key in totals:
                raise ValueError("SerpApi returned duplicate lifetime metrics.")
            totals[key] = _count(row[key]["all"])
    if totals.keys() != fields:
        raise ValueError("SerpApi omitted a lifetime metric.")
    return totals


def fetch_profile(author_id, api_key):
    """Return lifetime metrics and (Scholar article ID, title, citation count) rows."""
    start = 0
    papers = []
    seen = set()
    try:
        while True:
            page = _request_page(author_id, api_key, start)
            if start == 0:
                totals = _metrics(page)
            articles = page["articles"]
            if not isinstance(articles, list) or not articles:
                raise ValueError("SerpApi returned no articles for a requested page.")
            for article in articles:
                article_id, title = article["citation_id"], article["title"]
                if not isinstance(article_id, str) or not isinstance(title, str) or not title.strip():
                    raise ValueError("SerpApi returned an incomplete article.")
                if article_id in seen:
                    raise ValueError("SerpApi returned overlapping article results.")
                seen.add(article_id)
                cited_by = article.get("cited_by")
                value = None if cited_by is None else cited_by.get("value")
                papers.append((article_id, title.strip(), None if value is None else _count(value)))

            next_url = page.get("serpapi_pagination", {}).get("next")
            if not next_url:
                return totals, papers
            # Only read the offset. Credentials are attached to the fixed endpoint above.
            query = parse_qs(urlsplit(next_url).query)
            offsets = query.get("start", []) + query.get("cstart", [])
            start += len(articles)
            if offsets != [str(start)]:
                raise ValueError("SerpApi returned a noncontiguous next page.")
    except (AttributeError, KeyError, TypeError):
        raise ValueError("SerpApi returned an unexpected profile format.") from None
