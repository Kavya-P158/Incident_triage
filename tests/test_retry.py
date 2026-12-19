from unittest.mock import patch

from app.model.schema import IncidentTriage
from app.services.extraction import extract_incident_data


valid_result=IncidentTriage(
    category="hardware",
    severity="high",
    entities="Reactor R-101",
    confidence=0.8,
    needs_human_review=True
)
def test_retry_success():
    fake_response=[
        {
            "parsed":None,
            "parsing_error":ValueError("Invalid severity: extreme")
        },
        {
            "parsed":valid_result,
            "parsing_error":None
        }
    ]
    with patch("app.services.extraction.get_llmclient") as mock_get_llmclient:
        mock_invoke = mock_get_llmclient.return_value.invoke
        mock_invoke.side_effect = fake_response
        result=extract_incident_data("Reactor R-101 temperature exceeded limit")
        assert result.category=="hardware"
        assert mock_invoke.call_count==2

        second_call_messages=(mock_invoke.call_args_list[1].args[0])

        assert any(
          "Invalid severity: extreme" in message["content"] for message in second_call_messages
        )
