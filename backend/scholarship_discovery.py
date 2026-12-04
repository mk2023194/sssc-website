"""Scheduled discovery of scholarship leads for SSSC.

Feed results are imported as pending_review. They are never shown publicly until
an SSSC administrator verifies the official provider page and publishes them.
"""
import html
import logging
import os
import re
from urllib.parse import urlparse

import feedparser
from sqlalchemy import func

from app import app
from extensions import db
from models import Listing

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
log = logging.getLogger("sssc.scholarship_discovery")

DEFAULT_FEEDS = [
    "https://news.google.com/rss/search?q=scholarship+fully+funded+international+students&hl=en&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=scholarship+South+Sudan+students&hl=en&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=African+students+scholarship+2027&hl=en&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=international+scholarship+undergraduate+masters+PhD&hl=en&gl=US&ceid=US:en",
]

KEYWORDS = ("scholarship", "bursary", "fellowship", "grant", "studentship", "funding")
MAX_ITEMS = int(os.getenv("SCHOLARSHIP_DISCOVERY_MAX_ITEMS", "40"))


def clean_text(value):
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", value).strip()[:2500]


def source_name(url):
    host = (urlparse(url).hostname or "Unknown source").lower()
    return host.removeprefix("www.")


def configured_feeds():
    raw = os.getenv("SCHOLARSHIP_DISCOVERY_FEEDS", "").strip()
    if not raw:
        return DEFAULT_FEEDS
    return [item.strip() for item in raw.splitlines() if item.strip().startswith("https://")]


def discover():
    added = 0
    seen_this_run = set()

    with app.app_context():
        for feed_url in configured_feeds():
            try:
                parsed = feedparser.parse(feed_url, request_headers={"User-Agent": "SSSC-ScholarshipDiscovery/1.0"})
                if parsed.bozo and not parsed.entries:
                    log.warning("Feed could not be parsed: %s", feed_url)
                    continue

                for entry in parsed.entries[:MAX_ITEMS]:
                    title = clean_text(entry.get("title"))
                    link = (entry.get("link") or "").strip()
                    summary = clean_text(entry.get("summary") or entry.get("description") or "")
                    combined = (title + " " + summary).lower()

                    if not title or not link.startswith("https://"):
                        continue
                    if not any(word in combined for word in KEYWORDS):
                        continue

                    normalized = re.sub(r"\W+", "", title.casefold())
                    if normalized in seen_this_run:
                        continue
                    seen_this_run.add(normalized)

                    exists = Listing.query.filter(func.lower(Listing.title) == title.casefold()).first()
                    if exists:
                        continue

                    publisher = source_name(link)
                    description = (
                        "DISCOVERY STATUS: Pending SSSC verification. This record was collected "
                        "automatically and is not yet confirmed as an active scholarship. "
                        "Do not publish until an administrator checks the original provider's "
                        "official page, eligibility, funding coverage, application route and deadline.\n\n"
                        f"DISCOVERED SOURCE: {publisher}\n"
                        f"SOURCE ARTICLE: {link}\n\n"
                        f"FEED SUMMARY: {summary or 'No summary supplied by the feed.'}\n\n"
                        "FUNDING TYPE: To be confirmed (fully funded / partially funded / tuition-only / stipend).\n"
                        "ELIGIBILITY AND DEADLINE: To be verified from the official provider."
                    )
                    item = Listing(
                        kind="scholarship",
                        title=title[:200],
                        organization=publisher[:180],
                        description=description,
                        country="International",
                        application_url=None,
                        deadline=None,
                        source_url=link,
                        application_status="unknown",
                        status="pending_review",
                    )
                    db.session.add(item)
                    added += 1

                    if added >= MAX_ITEMS:
                        break
                db.session.commit()
            except Exception:
                db.session.rollback()
                log.exception("Discovery feed failed: %s", feed_url)

        log.info("Scholarship discovery finished: %s new leads queued for review", added)
    return added


if __name__ == "__main__":
    discover()
