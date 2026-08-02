# backend/app/graph/neo4j_client.py

import logging
from typing import Optional
from neo4j import GraphDatabase, Driver, Session

from app.core.config import settings

logger = logging.getLogger("app.graph.neo4j_client")


class Neo4jClient:
    """
    Singleton connection manager for Neo4j Graph Database.
    """

    def __init__(self):
        self._driver: Optional[Driver] = None

    def get_driver(self) -> Optional[Driver]:
        """
        Retrieves or initializes the singleton Neo4j driver connection pool.
        Returns None if connection parameters are invalid or driver fails to initialize.
        """
        if self._driver is None:
            try:
                uri = settings.NEO4J_URI
                username = settings.NEO4J_USERNAME
                password = settings.NEO4J_PASSWORD

                if not uri:
                    logger.warning("NEO4J_URI is not set. Neo4j driver will not be initialized.")
                    return None

                self._driver = GraphDatabase.driver(
                    uri,
                    auth=(username, password),
                )
                logger.info(f"Initialized Neo4j driver connection for URI: {uri}")
            except Exception as e:
                logger.error(f"Failed to create Neo4j driver: {e}")
                self._driver = None

        return self._driver

    def get_session(self) -> Optional[Session]:
        """
        Creates and returns a new Neo4j Session from the active driver pool.
        Returns None if driver is unavailable.
        """
        driver = self.get_driver()
        if driver is None:
            logger.warning("Neo4j driver unavailable; session cannot be created.")
            return None
        return driver.session()

    def verify_connectivity(self) -> bool:
        """
        Lightweight connectivity verification check.
        Returns True if Neo4j is reachable and authenticated, False otherwise.
        Never raises an exception.
        """
        try:
            driver = self.get_driver()
            if driver is None:
                return False
            driver.verify_connectivity()
            logger.info("Neo4j connection verified successfully.")
            return True
        except Exception as e:
            logger.warning(f"Neo4j connectivity check failed: {e}")
            return False

    def close(self) -> None:
        """
        Closes the active Neo4j driver connection pool safely.
        """
        if self._driver is not None:
            try:
                self._driver.close()
                logger.info("Closed Neo4j driver connection.")
            except Exception as e:
                logger.error(f"Error while closing Neo4j driver: {e}")
            finally:
                self._driver = None


neo4j_client = Neo4jClient()
