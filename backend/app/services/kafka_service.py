"""
LifeSync — Kafka Service (Stub for MVP)
Real Kafka integration with fallback to direct processing.
"""

import json
import logging
from typing import Optional

logger = logging.getLogger("lifesync.kafka")


class KafkaService:
    """Kafka producer/consumer service. Uses direct processing as fallback."""

    def __init__(self, bootstrap_servers: str = "localhost:9093"):
        self.bootstrap_servers = bootstrap_servers
        self.producer = None
        self.connected = False
        self._try_connect()

    def _try_connect(self):
        """Try to connect to Kafka. Fail silently for MVP."""
        import socket
        try:
            host, port = self.bootstrap_servers.split(":")
            with socket.create_connection((host, int(port)), timeout=0.5):
                pass
            
            from confluent_kafka import Producer
            self.producer = Producer({
                "bootstrap.servers": self.bootstrap_servers,
                "client.id": "lifesync-api",
            })
            self.connected = True
            logger.info("Connected to Kafka")
        except Exception as e:
            logger.warning(f"Kafka not available: {e}. Using direct processing.")
            self.connected = False

    def produce_transaction(self, transaction: dict):
        """Produce transaction to txn.raw topic."""
        if self.connected and self.producer:
            try:
                self.producer.produce(
                    "txn.raw",
                    key=str(transaction.get("customer_id", "")),
                    value=json.dumps(transaction, default=str),
                )
                self.producer.flush(timeout=5)
            except Exception as e:
                logger.error(f"Failed to produce transaction: {e}")

    def produce_life_event(self, event: dict):
        """Produce life event to life.events.detected topic."""
        if self.connected and self.producer:
            try:
                self.producer.produce(
                    "life.events.detected",
                    key=str(event.get("customer_id", "")),
                    value=json.dumps(event, default=str),
                )
                self.producer.flush(timeout=5)
            except Exception as e:
                logger.error(f"Failed to produce life event: {e}")

    def produce_nudge(self, nudge: dict):
        """Produce nudge to nudge.queue topic."""
        if self.connected and self.producer:
            try:
                self.producer.produce(
                    "nudge.queue",
                    key=str(nudge.get("customer_id", "")),
                    value=json.dumps(nudge, default=str),
                )
                self.producer.flush(timeout=5)
            except Exception as e:
                logger.error(f"Failed to produce nudge: {e}")

    def health_check(self) -> dict:
        """Check Kafka connection health."""
        return {
            "connected": self.connected,
            "bootstrap_servers": self.bootstrap_servers,
        }


# Singleton
kafka_service = KafkaService()
