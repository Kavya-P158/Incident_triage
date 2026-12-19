
from fastapi import HTTPException
from app.model.schema import IncidentTriage
from dotenv import load_dotenv
import logging
import groq
from app.errors import ExtractionFailedError,LLMUnavailableError

load_dotenv()  # Load environment variables from .env file

logger=logging.getLogger(__name__)
# MAX_RETRIES=2


SYSTEM_PROMPT= """
You are an incident triage assistant specializing in IT service management incident tickets. Your task is to analyze the provided incident description and extract  information about the incident. 
Analyse the raw text and extract the follwing information:

1.Category
2.Severity
3.Entities: Entities are any important names,equipments,temperature,identifiers,measurements or other details.
4.Confidence:Provide a confidence score between 0 -1 about the certainty of your incident extraction.Lower the score when the input is ambiguous or incomplete
5.Needs human review: Indicate whether the incident requires human review based on the extracted information. 
Set human review to true if:
1. The incident is critical or high severity
2. The incident has quality specifications that has been violated
3. The incident has any safety or security concerns
4. The incident has confidence score below 0.5

Otherwise set to false.

Do not reinvent anything new. Only extract the information that is present in the incident description."""
TRANSIENT_ERRORS=(groq.APIConnectionError,groq.RateLimitError,groq.InternalServerError)
def extract_incident_data(incident,llm,max_retries,request_id)->IncidentTriage:


    validation_error=None

    logger.info("Starting incident data extraction.")
    for attempts in range(max_retries):
        messages= [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": incident},
                    ]
        if validation_error:
            logger.warning(f"Previous attempt failed with validation error: {validation_error}. Retrying...")
            messages.append({"role": "system", "content": f"The previous run failed with Validation error: {validation_error}. Please correct the output and follow the schema exactly"})

  
        
       
        try:
            incident_triage: IncidentTriage = llm.invoke(
                messages
            )
        except TRANSIENT_ERRORS as e:
            logger.error(f"Transient error occurred while invoking LLM: {e}")
            raise LLMUnavailableError(type(e).__name__) from e
        usage=getattr(incident_triage["raw"],"usage_metadata",None) or {}
        parsed_output=str(incident_triage.get("raw"))
        parsed_error=incident_triage.get("parsing_error")
        parsed_result=incident_triage.get("parsed")
        logging.info("LLM executed", extra={"request_id":request_id,"attempts":attempts,
                                                    "input_tokens":usage.get("input_tokens"),
                                                    "output_tokens":usage.get("output_tokens")})
  
        if parsed_error is None and parsed_result:
            logger.info("LLM Extraction successful.")
            return parsed_result
        if parsed_error:
            logger.warning(f"Parsing error occurred: {parsed_error}")
            validation_error=str(parsed_error)
        

    logger.error("Maximum retries reached. Unable to extract incident data.")
    raise ExtractionFailedError(attempts=max_retries, last_error=parsed_error)
    raise HTTPException(status_code=502, detail="Maximum retries reached. Unable to extract incident data.")
        
        