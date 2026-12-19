from app.logging_config import setup_logging
import logging
setup_logging()

logger=logging.getLogger(__name__)

logger.info("message plain")
logger.info("llm_call",extra={"request_id":"123","attempts":2})
logger.warning("slow call",extra={"latency_ms":4200})