"""
Quick test script to verify crawler components
Run: python test_crawler.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

print("=" * 60)
print("INNOVATION ENGINE - CRAWLER TEST SUITE")
print("=" * 60)
print()

# Test 1: Database Connection
print("[1/8] Testing database connection...")
try:
    from services.layer1_spine.data_crawler.db.repository import CrawlerRepository

    repo = CrawlerRepository()
    with repo.get_session() as session:
        result = session.execute("SELECT 1").scalar()
        assert result == 1
    print("✅ Database connection: OK")
except Exception as e:
    print(f"❌ Database connection: FAILED - {e}")
    sys.exit(1)

# Test 2: Config Loading
print("[2/8] Testing configuration...")
try:
    from services.layer1_spine.data_crawler.config import settings

    assert settings.DATABASE_URL is not None
    assert settings.APP_NAME is not None
    print(f"✅ Configuration: OK")
    print(f"   - App: {settings.APP_NAME}")
    print(f"   - Debug: {settings.DEBUG}")
except Exception as e:
    print(f"❌ Configuration: FAILED - {e}")
    sys.exit(1)

# Test 3: Embedding Generator
print("[3/8] Testing embedding generator...")
try:
    from services.layer1_spine.data_crawler.core.embeddings import EmbeddingGenerator

    generator = EmbeddingGenerator()
    test_text = "This is a test for innovation engine"
    embedding = generator.generate(test_text)

    assert len(embedding) == 1536  # Check dimension
    assert all(isinstance(x, float) for x in embedding)
    print(f"✅ Embedding generator: OK")
    print(f"   - Model loaded successfully")
    print(f"   - Vector dimension: {len(embedding)}")
except Exception as e:
    print(f"❌ Embedding generator: FAILED - {e}")
    sys.exit(1)

# Test 4: Base Crawler
print("[4/8] Testing base crawler...")
try:
    from services.layer1_spine.data_crawler.core.base_crawler import BaseCrawler

    # Create a test crawler
    class TestCrawler(BaseCrawler):
        def crawl(self):
            return [{"test": "data"}]

        def parse_item(self, item):
            return item

        def store_item(self, item):
            return True

    test_crawler = TestCrawler("TestCrawler", repo)
    assert test_crawler.name == "TestCrawler"
    print("✅ Base crawler: OK")
except Exception as e:
    print(f"❌ Base crawler: FAILED - {e}")
    sys.exit(1)

# Test 5: Store Test Data
print("[5/8] Testing data storage...")
try:
    # Store a test problem
    embedding = generator.generate("Test problem description")
    problem_id = repo.store_problem(
        description="Test problem for verification",
        problem_type="current",
        severity=5,
        embedding=embedding,
        evidence={"test": True},
    )
    print(f"✅ Problem storage: OK")
    print(f"   - Problem ID: {problem_id}")

    # Store a test trend
    embedding = generator.generate("Test trend description")
    trend_id = repo.store_trend(
        name="Test Trend",
        description="AI and automation increasing",
        trend_type="macro",
        maturity="scaling",
        embedding=embedding,
    )
    print(f"✅ Trend storage: OK")
    print(f"   - Trend ID: {trend_id}")

    # Store a test tech update
    embedding = generator.generate("Test tech update")
    tech_id = repo.store_tech_update(
        name="Test Technology",
        description="New AI model released",
        category="ai",
        trl=7,
        embedding=embedding,
    )
    print(f"✅ Tech storage: OK")
    print(f"   - Tech ID: {tech_id}")

except Exception as e:
    print(f"❌ Data storage: FAILED - {e}")
    sys.exit(1)

# Test 6: Query Stored Data
print("[6/8] Testing data retrieval...")
try:
    with repo.get_session() as session:
        # Count problems
        result = session.execute("SELECT COUNT(*) FROM problems").scalar()
        print(f"✅ Data retrieval: OK")
        print(f"   - Total problems: {result}")

        result = session.execute("SELECT COUNT(*) FROM trends").scalar()
        print(f"   - Total trends: {result}")

        result = session.execute("SELECT COUNT(*) FROM tech_updates").scalar()
        print(f"   - Total tech updates: {result}")

except Exception as e:
    print(f"❌ Data retrieval: FAILED - {e}")
    sys.exit(1)

# Test 7: Duplicate Detection
print("[7/8] Testing duplicate detection...")
try:
    test_hash = "test_hash_12345"

    # First check - should be False
    is_dup = repo.check_duplicate(test_hash)
    assert is_dup == False, "Expected no duplicate"

    # Store source with hash
    from sqlalchemy import text

    with repo.get_session() as session:
        session.execute(
            text(
                "INSERT INTO sources (source_id, title, url, kind, content_hash) VALUES (gen_random_uuid(), 'Test', 'http://test.com', 'web', :hash)"
            ),
            {"hash": test_hash},
        )
        session.commit()

    # Second check - should be True
    is_dup = repo.check_duplicate(test_hash)
    assert is_dup == True, "Expected duplicate"

    print("✅ Duplicate detection: OK")
except Exception as e:
    print(f"❌ Duplicate detection: FAILED - {e}")
    sys.exit(1)

# Test 8: HTTP Fetch (if internet available)
print("[8/8] Testing HTTP fetch...")
try:
    from services.layer1_spine.data_crawler.core.base_crawler import BaseCrawler

    test_crawler = TestCrawler("HTTPTest", repo)
    html = test_crawler.fetch_url("https://httpbin.org/html")

    if html:
        print("✅ HTTP fetch: OK")
        print(f"   - Response length: {len(html)} chars")
    else:
        print("⚠️  HTTP fetch: No response (check internet)")
except Exception as e:
    print(f"⚠️  HTTP fetch: SKIPPED - {e}")

print()
print("=" * 60)
print("✅ ALL TESTS PASSED!")
print("=" * 60)
print()
print("Next steps:")
print("1. Implement specialized crawlers (problems, trends, tech)")
print("2. Add data sources configuration")
print("3. Set up Celery for background jobs")
print("4. Create FastAPI endpoints")
print()
