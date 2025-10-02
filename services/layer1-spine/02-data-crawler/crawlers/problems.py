from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, TYPE_CHECKING
from urllib.parse import urlencode

from bs4 import BeautifulSoup
from loguru import logger

from config import settings
from core.base_crawler import BaseCrawler

if TYPE_CHECKING:
    from db.repository import CrawlerRepository


class ProblemsCrawler(BaseCrawler):
    """Crawler that aggregates problem statements from community-driven sources."""

    REDDIT_SUBREDDITS: tuple[str, ...] = ("Entrepreneur", "startups", "smallbusiness")
    REDDIT_LIMIT: int = 25
    HN_LIMIT: int = 25
    PRODUCT_HUNT_LIMIT: int = 20
    TWITTER_MAX_RESULTS: int = 50

    HN_API_URL: str = "https://hn.algolia.com/api/v1/search_by_date"
    PRODUCT_HUNT_COMMENTS_URL: str = "https://api.producthunt.com/v1/comments"
    TWITTER_API_URL: str = "https://api.twitter.com/2/tweets/search/recent"
    REDDIT_SEARCH_TEMPLATE: str = (
        "https://www.reddit.com/r/{subreddit}/search.json?{query}"
    )
    TWITTER_QUERY: str = (
        "(problem OR \"pain point\" OR struggling) "
        "(startup OR founder OR business) -is:retweet lang:en"
    )

    def __init__(self, repository: "CrawlerRepository"):
        super().__init__("ProblemsCrawler", repository)

    def crawl(self) -> List[Dict[str, Any]]:
        """Fetch raw items from all supported community sources."""
        candidates: List[Dict[str, Any]] = []
        logger.info("Crawling Reddit communities for problem signals")
        candidates.extend(self._crawl_reddit())

        logger.info("Crawling Hacker News Ask HN threads")
        candidates.extend(self._crawl_hacker_news())

        logger.info("Crawling Product Hunt comments")
        candidates.extend(self._crawl_product_hunt())

        logger.info("Crawling Twitter conversations")
        candidates.extend(self._crawl_twitter())

        logger.info("Aggregated {} raw problem candidates", len(candidates))
        return candidates

    def parse_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a raw item into the problem schema required by the repository."""
        description = self._clean_text(self._compose_description(item))
        if not description:
            raise ValueError("Empty description after cleaning")

        severity = self._estimate_severity(item)
        problem_type = self._infer_problem_type(description, item)
        evidence = {
            "source": item.get("source"),
            "source_name": item.get("source_name"),
            "url": item.get("url"),
            "title": item.get("title"),
            "author": item.get("author"),
            "timestamp": self._safe_isoformat(item.get("timestamp")),
            "metrics": item.get("metrics"),
            "context": self._clean_text(item.get("context", "")) if item.get("context") else None,
        }

        return {
            "description": description,
            "problem_type": problem_type,
            "severity": severity,
            "evidence": evidence,
            "title": item.get("title"),
            "url": item.get("url"),
        }

    def store_item(self, item: Dict[str, Any]) -> bool:
        """Persist the parsed problem to the database."""
        try:
            embedding = self.generate_embedding(item["description"])
            evidence = item["evidence"]
            problem_id = self.repository.store_problem(
                description=item["description"],
                problem_type=item["problem_type"],
                severity=item["severity"],
                embedding=embedding,
                evidence=evidence,
            )
            if item.get("url"):
                title = item.get("title") or item["description"][:120]
                try:
                    self.store_source(url=item["url"], title=title, kind="problem")
                except Exception as exc:
                    logger.warning(
                        "Failed to store source reference for {}: {}", item.get("url"), exc
                    )
            logger.debug("Stored problem {}", problem_id)
            return True
        except Exception as exc:
            logger.error(
                "Failed to store problem from {}: {}", item.get("url"), exc
            )
            return False

    def _crawl_reddit(self) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        for subreddit in self.REDDIT_SUBREDDITS:
            params = {
                "q": "problem OR \"pain point\" OR struggling OR challenge",
                "restrict_sr": 1,
                "limit": self.REDDIT_LIMIT,
                "sort": "new",
                "t": "week",
            }
            url = self.REDDIT_SEARCH_TEMPLATE.format(
                subreddit=subreddit, query=urlencode(params)
            )
            headers = {"User-Agent": settings.USER_AGENT}
            response = self.fetch_url(url, headers=headers)
            if not response:
                logger.warning("No response received for subreddit r/{}", subreddit)
                continue
            try:
                payload = json.loads(response)
            except json.JSONDecodeError as exc:
                logger.error("Failed to decode Reddit payload for r/{}: {}", subreddit, exc)
                continue

            for child in payload.get("data", {}).get("children", []):
                post = child.get("data") or {}
                title = post.get("title") or ""
                body = post.get("selftext") or ""
                if not title.strip() and not body.strip():
                    continue
                timestamp = self._parse_timestamp(post.get("created_utc")) or datetime.now(
                    tz=timezone.utc
                )
                metrics = {
                    "score": post.get("ups", 0),
                    "num_comments": post.get("num_comments", 0),
                }
                items.append(
                    {
                        "source": "reddit",
                        "source_name": f"r/{subreddit}",
                        "title": title,
                        "body": body,
                        "url": f"https://www.reddit.com{post.get('permalink', '')}",
                        "author": post.get("author"),
                        "timestamp": timestamp,
                        "metrics": metrics,
                        "context": post.get("link_flair_text"),
                    }
                )

        logger.debug("Reddit crawl produced {} items", len(items))
        return items

    def _crawl_hacker_news(self) -> List[Dict[str, Any]]:
        params = {"tags": "ask_hn", "hitsPerPage": self.HN_LIMIT}
        url = f"{self.HN_API_URL}?{urlencode(params)}"
        headers = {"User-Agent": settings.USER_AGENT}
        response = self.fetch_url(url, headers=headers)
        if not response:
            logger.warning("No response received from Hacker News API")
            return []

        try:
            payload = json.loads(response)
        except json.JSONDecodeError as exc:
            logger.error("Failed to decode Hacker News payload: {}", exc)
            return []

        items: List[Dict[str, Any]] = []
        for hit in payload.get("hits", []):
            title = hit.get("title") or ""
            body = hit.get("story_text") or hit.get("comment_text") or ""
            if not title.strip() and not body.strip():
                continue
            timestamp = (
                self._parse_timestamp(hit.get("created_at_i"))
                or self._parse_timestamp(hit.get("created_at"))
                or datetime.now(tz=timezone.utc)
            )
            metrics = {
                "points": hit.get("points", 0),
                "num_comments": hit.get("num_comments", 0),
            }
            items.append(
                {
                    "source": "hacker_news",
                    "source_name": "Hacker News",
                    "title": title,
                    "body": body,
                    "url": f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                    "author": hit.get("author"),
                    "timestamp": timestamp,
                    "metrics": metrics,
                    "context": hit.get("_highlightResult", {}).get("story_text", {}).get(
                        "value"
                    ),
                }
            )

        logger.debug("Hacker News crawl produced {} items", len(items))
        return items

    def _crawl_product_hunt(self) -> List[Dict[str, Any]]:
        token = settings.PRODUCT_HUNT_TOKEN
        if not token:
            logger.warning(
                "Skipping Product Hunt crawl because PRODUCT_HUNT_TOKEN is not configured"
            )
            return []

        params = {
            "per_page": self.PRODUCT_HUNT_LIMIT,
            "order": "desc",
            "search[body]": "problem OR pain OR struggle",
        }
        url = f"{self.PRODUCT_HUNT_COMMENTS_URL}?{urlencode(params)}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": settings.USER_AGENT,
        }
        response = self.fetch_url(url, headers=headers)
        if not response:
            logger.warning("No response received from Product Hunt API")
            return []

        try:
            payload = json.loads(response)
        except json.JSONDecodeError as exc:
            logger.error("Failed to decode Product Hunt payload: {}", exc)
            return []

        comments = payload.get("comments", [])
        items: List[Dict[str, Any]] = []
        for comment in comments:
            body = comment.get("body") or ""
            if not body.strip():
                continue
            post = comment.get("post") or {}
            timestamp = (
                self._parse_timestamp(comment.get("created_at"))
                or datetime.now(tz=timezone.utc)
            )
            votes = comment.get("votes") or {}
            if isinstance(votes, dict):
                vote_count = votes.get("count", 0)
            else:
                vote_count = votes or 0
            metrics = {
                "votes": vote_count,
                "child_comments": comment.get("child_comments_count", 0),
            }
            comment_url = comment.get("url") or post.get("discussion_url")
            items.append(
                {
                    "source": "product_hunt",
                    "source_name": "Product Hunt",
                    "title": post.get("name"),
                    "body": body,
                    "url": comment_url,
                    "author": (comment.get("user") or {}).get("name"),
                    "timestamp": timestamp,
                    "metrics": metrics,
                    "context": post.get("tagline"),
                }
            )

        logger.debug("Product Hunt crawl produced {} items", len(items))
        return items

    def _crawl_twitter(self) -> List[Dict[str, Any]]:
        token = settings.TWITTER_BEARER_TOKEN
        if not token:
            logger.warning(
                "Skipping Twitter crawl because TWITTER_BEARER_TOKEN is not configured"
            )
            return []

        params = {
            "query": self.TWITTER_QUERY,
            "max_results": min(self.TWITTER_MAX_RESULTS, 100),
            "tweet.fields": "created_at,lang,public_metrics,author_id",
            "expansions": "author_id",
            "user.fields": "username,name",
        }
        url = f"{self.TWITTER_API_URL}?{urlencode(params)}"
        headers = {
            "Authorization": f"Bearer {token}",
            "User-Agent": settings.USER_AGENT,
        }
        response = self.fetch_url(url, headers=headers)
        if not response:
            logger.warning("No response received from Twitter API")
            return []

        try:
            payload = json.loads(response)
        except json.JSONDecodeError as exc:
            logger.error("Failed to decode Twitter payload: {}", exc)
            return []

        users = {user["id"]: user for user in payload.get("includes", {}).get("users", [])}
        items: List[Dict[str, Any]] = []
        for tweet in payload.get("data", []):
            if tweet.get("lang") != "en":
                continue
            author = users.get(tweet.get("author_id"), {})
            username = author.get("username") or "unknown"
            timestamp = (
                self._parse_timestamp(tweet.get("created_at"))
                or datetime.now(tz=timezone.utc)
            )
            text = tweet.get("text") or ""
            metrics = tweet.get("public_metrics") or {}
            url = f"https://twitter.com/{username}/status/{tweet.get('id')}"
            items.append(
                {
                    "source": "twitter",
                    "source_name": "Twitter",
                    "title": text.splitlines()[0][:120] if text else None,
                    "body": text,
                    "url": url,
                    "author": author.get("name") or username,
                    "timestamp": timestamp,
                    "metrics": metrics,
                    "context": text,
                }
            )

        logger.debug("Twitter crawl produced {} items", len(items))
        return items

    def _compose_description(self, item: Dict[str, Any]) -> str:
        parts = []
        for key in ("title", "body"):
            value = item.get(key)
            if isinstance(value, str) and value.strip():
                parts.append(value.strip())
        if not parts:
            context = item.get("context")
            if isinstance(context, str) and context.strip():
                parts.append(context.strip())
        return " - ".join(parts)

    def _clean_text(self, value: Optional[str]) -> str:
        if not value:
            return ""
        text = BeautifulSoup(value, "html.parser").get_text(" ", strip=True)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _infer_problem_type(self, description: str, item: Dict[str, Any]) -> str:
        # Keyword heuristics to classify the temporal horizon of the problem statement.
        text = description.lower()
        second_order_keywords = (
            "impact",
            "knock-on",
            "ripple",
            "downstream",
            "causes",
            "leads to",
            "because of",
            "resulting",
            "effects",
        )
        future_keywords = (
            "planning",
            "future",
            "will",
            "next quarter",
            "next year",
            "upcoming",
            "anticipate",
            "forecast",
        )
        if any(keyword in text for keyword in second_order_keywords):
            return "2nd_order"
        if any(keyword in text for keyword in future_keywords):
            return "future"
        if item.get("source") == "twitter" and "need to" in text:
            return "future"
        return "current"

    def _estimate_severity(self, item: Dict[str, Any]) -> int:
        metrics = item.get("metrics") or {}
        source = item.get("source")
        if source == "reddit":
            signal = metrics.get("score", 0) + metrics.get("num_comments", 0) * 2
            return self._normalize_signal(signal, 500)
        if source == "hacker_news":
            signal = metrics.get("points", 0) + metrics.get("num_comments", 0) * 1.5
            return self._normalize_signal(signal, 400)
        if source == "product_hunt":
            signal = metrics.get("votes", 0) * 2 + metrics.get("child_comments", 0)
            return self._normalize_signal(signal, 200)
        if source == "twitter":
            pm = metrics
            signal = (
                pm.get("like_count", 0)
                + pm.get("retweet_count", 0) * 2
                + pm.get("reply_count", 0) * 1.5
                + pm.get("quote_count", 0)
            )
            return self._normalize_signal(signal, 300)
        return 3

    def _normalize_signal(self, signal: float, max_signal: float) -> int:
        # Map engagement signals into a 1-10 severity scale.
        if signal <= 0:
            return 2
        ratio = min(signal, max_signal) / max_signal
        severity = int(round(ratio * 9)) + 1
        return max(1, min(10, severity))

    def _safe_isoformat(self, value: Optional[Any]) -> Optional[str]:
        timestamp = self._parse_timestamp(value)
        if not timestamp:
            return None
        return timestamp.replace(microsecond=0).isoformat()

    def _parse_timestamp(self, value: Optional[Any]) -> Optional[datetime]:
        if isinstance(value, datetime):
            return value
        if value is None:
            return None
        if isinstance(value, (int, float)):
            try:
                return datetime.fromtimestamp(float(value), tz=timezone.utc)
            except (ValueError, OSError, OverflowError):
                return None
        if isinstance(value, str):
            try:
                cleaned = value.replace("Z", "+00:00")
                dt = datetime.fromisoformat(cleaned)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except ValueError:
                return None
        return None
