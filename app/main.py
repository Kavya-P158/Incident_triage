

import logging
import uuid
import time
from app.logging_config import setup_logging

from fastapi import FastAPI, Request
from app import logging_config
from app.api.incident_api import incident_router

app=FastAPI()
app.include_router(incident_router)

# if __name__ == "__main__":
#     main()
setup_logging()
logger=logging.getLogger("app")

@app.middleware("http")
async def request_context(request:Request,call_next):
    request.state.request_id=request.headers.get("X-Request-ID",str(uuid.uuid4()))
    start=time.perf_counter()

    response=await call_next(request)

    response.headers["X-Request-ID"]=request.state.request_id
    latency_ms=(time.perf_counter()-start)*1000
    logger.info("Request completed",extra={"latency_ms":latency_ms,"request_id":request.state.request_id,"path":request.url.path,"status":response.status_code})

    return response