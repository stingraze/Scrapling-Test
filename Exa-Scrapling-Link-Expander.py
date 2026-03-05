#This is a sample to get words from URL that is first scraped by Scrapling and splits into words for expansion.
from scrapling import Fetcher
import os, re, sys
import requests
from urllib.parse import urlparse, unquote
#Set your key in your environment variable.
EXA_API_KEY = os.environ.get("EXA_API_KEY")
EXA_SEARCH_URL = "https://api.exa.ai/search"  # confirm if this matches your Exa setup

def link_to_tokens(link: str) -> list[str]:
    # Normalize + decode
    link = unquote(link or "").strip().lower()
    if not link:
        return []

    # Drop scheme and query/fragment; keep hostname + path
    try:
        p = urlparse(link)
        text = f"{p.netloc} {p.path}"
    except Exception:
        text = link

    # Tokenize on non-alphanumerics, keep reasonable token lengths
    tokens = [t for t in re.split(r"[^a-z0-9]+", text) if 2 <= len(t) <= 32]
    # Dedup while preserving order
    seen = set()
    out = []
    for t in tokens:
        if t not in seen:
            out.append(t)
            seen.add(t)
    return out

def exa_search(query: str, num_results: int = 5) -> list[dict]:
    if not EXA_API_KEY:
        raise RuntimeError("Missing EXA_API_KEY environment variable")

    headers = {
        "Authorization": f"Bearer {EXA_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "query": query,
        "numResults": num_results,
    }
    r = requests.post(EXA_SEARCH_URL, json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    data = r.json()
    # Depending on Exa response shape, this might be `data["results"]`
    return data.get("results", [])

def main():
    url = sys.argv[1]
    page = Fetcher.get(url)

    links = page.css("a::attr(href)")

    # Scrapling may return a selector list; ensure strings
    links = [str(l).strip() for l in links if str(l).strip()]

    for link in links:
        tokens = link_to_tokens(link)
        if not tokens:
            continue

        query = " ".join(tokens)
        print(f"\n# link: {link}")
        print(f"# tokens: {tokens}")
        print(f"# exa query: {query}")

        try:
            results = exa_search(query, num_results=5)
        except Exception as e:
            print(f"Exa error: {e}")
            continue
        print("From Exa:")    
        # Print Exa results
        for item in results:
            # fields depend on Exa; adjust after you confirm response shape

            print(item.get("url") or item)

if __name__ == "__main__":
    main()
