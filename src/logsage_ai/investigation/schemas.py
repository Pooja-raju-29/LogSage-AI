from pydantic import BaseModel


class InvestigationReport(BaseModel):

    incident_assessment: str
    event_timeline: list[str]
    affected_components: list[str]
    possible_root_cause: str
    supporting_evidence: list[str]
    recommended_actions: list[str]
    limitations: list[str]