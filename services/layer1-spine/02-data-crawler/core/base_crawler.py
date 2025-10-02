import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Any
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential
import hashlib
import time
from abc import ABC, abstractmethod
from datetime import datetime

from config import settings
from db.repository import CrawlerRepository
from core.embeddings import EmbeddingGenerator


class BaseCrawler(ABC):
    """Base class for all crawlers with common functionality"""

    def __init__(self, name: str, repository: CrawlerRepository):
        self.name = name
        self.repository = repository
        self.embedding_generator = EmbeddingGenerator()
        self.session = self._create_session()
        logger.info(f"Initialized {self.name} crawler")

    def _create_session(self) -> requests.Session:
        """Create HTTP session with retry logic"""
        session = requests.Session()
        session.headers.update(
            {
                "User-Agent": settings.USER_AGENT,
                "Accept": "text/html,application/json",
                "Accept-Language": "en-US,en;q=0.9",
            }
        )
        return session

    @retry(
        stop=stop_after_attempt(settings.MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=4, max=10),
    )
    def fetch_url(self, url: str, headers: Optional[Dict] = None) -> Optional[str]:
        """Fetch URL with retry logic and rate limiting"""
        try:
            time.sleep(settings.DOWNLOAD_DELAY)

            response = self.session.get(
                url, headers=headers, timeout=settings.REQUEST_TIMEOUT
            )
            response.raise_for_status()

            logger.debug(f"Successfully fetched: {url}")
            return response.text

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def parse_html(self, html: str) -> BeautifulSoup:
        """Parse HTML content"""
        return BeautifulSoup(html, "lxml")

    def generate_content_hash(self, content: str) -> str:
        """Generate hash for deduplication"""
        return hashlib.sha256(content.encode()).hexdigest()

    def check_duplicate(self, content_hash: str) -> bool:
        """Check if content already exists"""
        return self.repository.check_duplicate(content_hash)

    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding vector for text"""
        return self.embedding_generator.generate(text)

    def store_source(self, url: str, title: str, kind: str) -> str:
        """Store source in database"""
        return self.repository.store_source(url=url, title=title, kind=kind)

    @abstractmethod
    def crawl(self) -> List[Dict[str, Any]]:
        """Main crawl method - must be implemented by subclasses"""
        pass

    @abstractmethod
    def parse_item(self, item: Any) -> Dict[str, Any]:
        """Parse individual item - must be implemented by subclasses"""
        pass

    @abstractmethod
    def store_item(self, item: Dict[str, Any]) -> bool:
        """Store item in database - must be implemented by subclasses"""
        pass

    def run(self) -> Dict[str, Any]:
        """Execute full crawl cycle"""
        start_time = time.time()
        logger.info(f"Starting {self.name} crawler")

        try:
            # Crawl
            items = self.crawl()
            logger.info(f"Found {len(items)} items")

            # Process and store
            stored_count = 0
            skipped_count = 0

            for item in items:
                try:
                    parsed = self.parse_item(item)

                    # Check for duplicates
                    content_hash = self.generate_content_hash(
                        parsed.get("description", "")
                    )

                    if self.check_duplicate(content_hash):
                        skipped_count += 1
                        continue

                    # Store
                    if self.store_item(parsed):
                        stored_count += 1

                except Exception as e:
                    logger.error(f"Error processing item: {e}")
                    continue

            duration = time.time() - start_time

            result = {
                "crawler": self.name,
                "status": "success",
                "found": len(items),
                "stored": stored_count,
                "skipped": skipped_count,
                "duration": f"{duration:.2f}s",
                "timestamp": datetime.now().isoformat(),
            }

            logger.info(
                f"Completed {self.name}: {stored_count} stored, {skipped_count} skipped"
            )
            return result

        except Exception as e:
            logger.error(f"Crawler error: {e}")
            return {
                "crawler": self.name,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
            }
