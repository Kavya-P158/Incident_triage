


import logging
from app.model.schema import ErrorResponse
from fastapi.responses import JSONResponse
from fastapi import Request

logger=logging.getLogger("app.errors")
class ExtractionFailedError(Exception):
    def __init__(self, attempts: int, last_error: str):
        super().__init__(f"Extraction failed after {attempts} attempts. Last error: {last_error}")
        self.attempts = attempts
        self.last_error = last_error

class LLMUnavailableError(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason=reason

def _error_response(request, status_code: int, error_code: str, message: str) -> JSONResponse:
    body= ErrorResponse(
        error=error_code,
        detail=message,
        request_id=getattr(request.state,"request_id", None)
    )
    return JSONResponse(status_code=status_code, content=body.model_dump())
async def extraction_failed_handler(request:Request,exc:ExtractionFailedError)->JSONResponse:
    logger.warning(f"Extraction failed after {exc.attempts} attempts. Last error: {exc.last_error}")
    return _error_response(
        request,502,"extraction_failed",
        f"Model output is invalid after {exc.attempts}",
    )
async def llm_unavailable_handler(request:Request,exc:LLMUnavailableError)->JSONResponse:
    logger.error(f"LLM is unavailable: {exc.reason}")
    response= _error_response(
        request,503,"llm_unavailable",
        f"LLM is unavailable: {exc.reason}",
    )   
    return response

def register_error_handlers(app):
    app.add_exception_handler(ExtractionFailedError, extraction_failed_handler)
    app.add_exception_handler(LLMUnavailableError, llm_unavailable_handler)