import json
from urllib.parse import quote
from urllib.request import Request, urlopen


"""Web agent: lightweight public-web fallback.

This agent uses DuckDuckGo's instant-answer API to provide a short
external-context result when a user asks for "latest" or web-oriented
information. It is a fallback and its results are explicitly marked as
unvalidated external context.
"""


def search_web(question: str) -> tuple[str, list[str]]:
    """Use DuckDuckGo's instant-answer API; return an explicit limitation if no result exists."""
    topic = quote(question)
    try:
        request = Request(f"https://api.duckduckgo.com/?q={topic}&format=json&no_html=1", headers={"User-Agent": "enterprise-qna-agent/1.0"})
        with urlopen(request, timeout=5) as response:  # nosec B310 - fixed HTTPS host
            payload = json.load(response)
        extract = payload.get("AbstractText")
        url = payload.get("AbstractURL")
        if extract and url:
            return extract, [url]
    except Exception:
        pass
    return "Web lookup is unavailable right now. Please try again or use internal enterprise data.", []
