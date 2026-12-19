import logging
import json
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
FIELDS=["request_id","attempts","path","status","latency_ms","input_tokens","output_tokens","cost_usd"]
class JsonFormatter(logging.Formatter): 
    def format(self,record):
        log_record={
            "timestamp":self.formatTime(record),
            "logger":record.name,
            "level":record.levelname,
            "message":record.getMessage()
        }
        for f in FIELDS:
            if hasattr(record,f):
                log_record[f]=getattr(record,f)
        return json.dumps(log_record)

def setup_logging():
    handler=logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO,handlers=[handler],force=True)