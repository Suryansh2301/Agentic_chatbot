
import requests
import feedparser
import re
import html

from urllib.parse import quote
from langchain_core.tools import tool


@tool
def search_news(query: str) -> str:
    """
    Search recent news using Google News RSS.

    Use this tool when users ask about:
    - Latest or current news
    - Breaking news
    - Technology and AI news
    - Indian and international news
    - Sports and business news
    - Current events

    Args:
        query: News topic or keywords to search.
    """

    search_query = f"{query.strip()} when:1d"

    url = (
        "https://news.google.com/rss/search?q="
        + quote(search_query)
        + "&hl=en-IN&gl=IN&ceid=IN:en"
    )

    try:
        response = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        response.raise_for_status()

        feed = feedparser.parse(response.content)

        if not feed.entries:
            return "No recent news articles found for this query."

        results = []

        for i, article in enumerate(feed.entries[:5], start=1):

            title = article.get("title", "No title")

            published = article.get(
                "published",
                article.get("updated", "Date unavailable")
            )

            link = article.get("link", "No link available")

            source_info = article.get("source", {})
            source = source_info.get("title", "Unknown publisher")

            summary = article.get("summary", "")
            summary = re.sub(r"<[^>]+>", "", summary)
            summary = html.unescape(summary)

            results.append(
                                    f"""
                    Article {i}
                    Title: {title}
                    Publisher: {source}
                    Published: {published}
                    Summary: {summary[:400]}
                    Link: {link}
                    """
                )

        return "\n".join(results)

    except requests.RequestException as e:
        return f"News search failed: {str(e)}"
