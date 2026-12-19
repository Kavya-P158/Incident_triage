from fastapi import APIRouter,Depends,Request
from app.services.extraction import extract_incident_data
from app.dependencies import get_llm_client
from app.dependencies import get_settings
from app.model.schema import IncidentTriage
incident_router=APIRouter()

@incident_router.post("/extract")
def execute_triage(incident:str,request:Request,
                   llm=Depends(get_llm_client),
                   settings=Depends(get_settings))->IncidentTriage:
    incident_data = None
    try:
        incident_data=extract_incident_data(incident, llm, settings.max_retries,request_id=request.state.request_id)
    except Exception as e:
        print(f"Error occurred while extracting incident data: {e}")
        
    return incident_data