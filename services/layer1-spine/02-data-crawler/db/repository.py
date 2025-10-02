from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from typing import List, Dict, Optional, Any
from datetime import datetime
from loguru import logger
import uuid

from config import settings


class CrawlerRepository:
    """Database operations for crawler"""

    def __init__(self):
        self.engine = create_engine(settings.DATABASE_URL)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()

    def check_duplicate(self, content_hash: str) -> bool:
        """Check if content hash already exists"""
        with self.get_session() as session:
            # Check in sources table
            result = session.execute(
                text("SELECT 1 FROM sources WHERE content_hash = :hash LIMIT 1"),
                {"hash": content_hash},
            ).first()
            return result is not None

    def store_source(self, url: str, title: str, kind: str) -> str:
        """Store source and return source_id"""
        with self.get_session() as session:
            source_id = str(uuid.uuid4())
            session.execute(
                text(
                    """
                    INSERT INTO sources (source_id, title, url, kind, fetched_at)
                    VALUES (:id, :title, :url, :kind, :fetched_at)
                """
                ),
                {
                    "id": source_id,
                    "title": title,
                    "url": url,
                    "kind": kind,
                    "fetched_at": datetime.now(),
                },
            )
            session.commit()
            return source_id

    def store_problem(
        self,
        description: str,
        problem_type: str,
        severity: int,
        embedding: List[float],
        evidence: Dict = None,
    ) -> str:
        """Store problem in database"""
        with self.get_session() as session:
            problem_id = str(uuid.uuid4())
            session.execute(
                text(
                    """
                    INSERT INTO problems 
                    (problem_id, description, problem_type, severity, embedding, evidence, created_at)
                    VALUES (:id, :desc, :type, :severity, :embedding, :evidence, :created)
                """
                ),
                {
                    "id": problem_id,
                    "desc": description,
                    "type": problem_type,
                    "severity": severity,
                    "embedding": embedding,
                    "evidence": evidence or {},
                    "created": datetime.now(),
                },
            )
            session.commit()
            logger.debug(f"Stored problem: {problem_id}")
            return problem_id

    def store_trend(
        self,
        name: str,
        description: str,
        trend_type: str,
        maturity: str,
        embedding: List[float],
        citations: Dict = None,
    ) -> str:
        """Store trend in database"""
        with self.get_session() as session:
            trend_id = str(uuid.uuid4())
            session.execute(
                text(
                    """
                    INSERT INTO trends
                    (trend_id, name, description, trend_type, maturity, embedding, citations, created_at)
                    VALUES (:id, :name, :desc, :type, :maturity, :embedding, :citations, :created)
                """
                ),
                {
                    "id": trend_id,
                    "name": name,
                    "desc": description,
                    "type": trend_type,
                    "maturity": maturity,
                    "embedding": embedding,
                    "citations": citations or {},
                    "created": datetime.now(),
                },
            )
            session.commit()
            logger.debug(f"Stored trend: {trend_id}")
            return trend_id

    def store_tech_update(
        self,
        name: str,
        description: str,
        category: str,
        trl: int,
        embedding: List[float],
        citations: Dict = None,
    ) -> str:
        """Store tech update in database"""
        with self.get_session() as session:
            tech_id = str(uuid.uuid4())
            session.execute(
                text(
                    """
                    INSERT INTO tech_updates
                    (tech_id, name, description, category, trl, embedding, citations, created_at)
                    VALUES (:id, :name, :desc, :category, :trl, :embedding, :citations, :created)
                """
                ),
                {
                    "id": tech_id,
                    "name": name,
                    "desc": description,
                    "category": category,
                    "trl": trl,
                    "embedding": embedding,
                    "citations": citations or {},
                    "created": datetime.now(),
                },
            )
            session.commit()
            logger.debug(f"Stored tech: {tech_id}")
            return tech_id

    def store_success_story(
        self,
        name: str,
        description: str,
        why_succeeded: str,
        embedding: List[float],
        key_factors: Dict = None,
    ) -> str:
        """Store success story in database"""
        with self.get_session() as session:
            success_id = str(uuid.uuid4())
            session.execute(
                text(
                    """
                    INSERT INTO success_stories
                    (success_id, name, description, why_succeeded, embedding, key_factors, created_at)
                    VALUES (:id, :name, :desc, :why, :embedding, :factors, :created)
                """
                ),
                {
                    "id": success_id,
                    "name": name,
                    "desc": description,
                    "why": why_succeeded,
                    "embedding": embedding,
                    "factors": key_factors or {},
                    "created": datetime.now(),
                },
            )
            session.commit()
            logger.debug(f"Stored success story: {success_id}")
            return success_id

    def store_failure_story(
        self,
        name: str,
        description: str,
        reason_codes: List[str],
        embedding: List[float],
        lessons: Dict = None,
    ) -> str:
        """Store failure story in database"""
        with self.get_session() as session:
            failure_id = str(uuid.uuid4())
            session.execute(
                text(
                    """
                    INSERT INTO failure_stories
                    (failure_id, name, description, reason_codes, embedding, lessons, created_at)
                    VALUES (:id, :name, :desc, :reasons, :embedding, :lessons, :created)
                """
                ),
                {
                    "id": failure_id,
                    "name": name,
                    "desc": description,
                    "reasons": reason_codes,
                    "embedding": embedding,
                    "lessons": lessons or {},
                    "created": datetime.now(),
                },
            )
            session.commit()
            logger.debug(f"Stored failure story: {failure_id}")
            return failure_id
