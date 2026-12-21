from dataclasses import fields
from datetime import datetime
from typing import Any

from engines.contracts.evidence import Engagement, EvidenceDocument

def map_db_row_to_evidence_document(row: dict[str, Any]) -> EvidenceDocument:
    engage_dict = {
        field.name: float(row[f"eng_{field.name}"])
        for field in fields(Engagement)
    }

    return EvidenceDocument(
        platform=row["platform"],
        source_table=row["source_table"],
        mysql_primary_key=row["mysql_primary_key"],
        content=row.get("title_or_content") or row.get("content"),
        published_at=datetime.fromtimestamp(row["published_at"]),
        engagement=engage_dict,
        hotness_score=float(row["hotness_score"])
    )
