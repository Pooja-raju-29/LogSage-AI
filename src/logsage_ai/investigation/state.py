from typing import TypedDict
import pandas as pd

from logsage_ai.investigation.schemas import InvestigationReport


class InvestigationState(TypedDict, total=False):

    df: pd.DataFrame
    selected_log: pd.Series
    evidence: pd.DataFrame
    safe_evidence: str
    report: InvestigationReport