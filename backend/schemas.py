"""Canonical input and public-rule preview contracts, independent of IO."""

from datetime import datetime
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Identifier = Annotated[str, Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_.:!/-]+$")]
Contract = Literal["API", "Data", "Event", "Auth"]
Risk = Literal["High", "Degraded", "Uncertain"]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceRecord(Model):
    source_id: str
    sheet_name: str
    row_number: int = Field(ge=1)
    record_kind: str
    payload: dict[str, Any]


class Component(Model):
    id: Identifier
    name: str = Field(min_length=1)
    domain: str | None = None
    kind: str | None = None
    criticality: str | None = None
    attrs: dict[str, Any] = Field(default_factory=dict)
    source_id: str


class Dependency(Model):
    edge_id: Identifier
    provider_id: Identifier
    consumer_id: Identifier
    dependency_kind: Literal["hard", "soft", "unknown"]
    origin: Literal["declared", "telemetry", "manual"] = "declared"
    contract_key: Contract | None
    evidence: Literal["Confirmed", "Observed", "Inferred"] | None
    source_ids: tuple[str, ...]

    @field_validator("contract_key", mode="before")
    @classmethod
    def normalize_missing_scope(cls, value: Any) -> Any:
        return None if value in (None, "", "*") else value


class Change(Model):
    type: Literal["unavailable", "incompatible"]
    contract_key: Contract | None = None
    description: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def check_scope(self):
        if (self.type == "incompatible") != (self.contract_key is not None):
            raise ValueError("incompatible requires a contract; unavailable must have no contract")
        return self


class PracticeChange(Model):
    change_id: Identifier
    component_id: Identifier
    change: Change
    source_id: str
    original_change_type: str
    urgency: str | None = None


class Observation(Model):
    observation_id: Identifier
    observed_at: datetime | None
    consumer_id: Identifier | None
    provider_id: Identifier | None
    calls: int | None = Field(default=None, ge=0, strict=True)
    status: Literal["OK", "Timeout", "Retry"] | None
    latency_ms: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    source_id: str
    resolved: bool


class WorkbookData(Model):
    source_sha256: str
    mapping_version: str
    components: tuple[Component, ...]
    dependencies: tuple[Dependency, ...]
    observations: tuple[Observation, ...]
    changes: tuple[PracticeChange, ...]
    sources: tuple[SourceRecord, ...]
    rules: dict[str, str]
    rules_match: bool
    counts: dict[str, int]
    warnings: tuple[str, ...]
    assumptions: tuple[str, ...]


class SimulationRequest(Model):
    dataset_id: UUID
    rule_set_id: UUID
    component_id: Identifier
    mode: Literal["benchmark", "exploratory"]
    change: Change


class IllustrativeRequest(Model):
    """Separate, unsaved engineering preview; never a benchmark request."""

    dataset_id: UUID
    component_id: Identifier
    change: Change


class Impact(Model):
    component_id: Identifier
    risk_label: Risk
    classification: Literal["root", "direct", "indirect"]
    structural_depth: int = Field(ge=0)
    minimum_depth: int = Field(ge=0)
    shortest_edge_path: tuple[str, ...]
    risk_edge_path: tuple[str, ...]
    uncertain_edge_path: tuple[str, ...] = ()
    source_ids: tuple[str, ...]
    uncertain_source_ids: tuple[str, ...] = ()
    rule_ids: tuple[str, ...]
    uncertainty_any: bool
    evidence_strength: Literal["None", "Weak", "Medium", "Strong"] = "None"
    known_risk: Risk | None = None
    recommended_action: str = ""
    reason: str


class PreviewResult(Model):
    schema_version: int = 4
    engine_version: str = "public-preview-0.6"
    rule_status: Literal["unverified"] = "unverified"
    mode: Literal["public_rule_preview"] = "public_rule_preview"
    persisted: Literal[False] = False
    component_id: Identifier
    change: Change
    includes_root: Literal[True] = True
    impacts: tuple[Impact, ...]
    counts: dict[str, int]
    visited_states: int
    warnings: tuple[str, ...]

    @model_validator(mode="after")
    def consistent_counts(self):
        expected = {
            "total_including_root": len(self.impacts),
            "affected_downstream": sum(i.classification != "root" for i in self.impacts),
            "direct": sum(i.classification == "direct" for i in self.impacts),
            "indirect": sum(i.classification == "indirect" for i in self.impacts),
            **{risk: sum(i.risk_label == risk for i in self.impacts)
               for risk in ("High", "Degraded", "Uncertain")},
        }
        if self.counts != expected:
            raise ValueError("counts must match the complete impact array")
        roots = [i for i in self.impacts if i.classification == "root"]
        if len(roots) != 1 or roots[0].component_id != self.component_id:
            raise ValueError("exactly one changed root is required")
        return self


class StoredResult(PreviewResult):
    mode: Literal["exploratory"] = "exploratory"
    persisted: Literal[True] = True


class SavedRun(Model):
    id: UUID
    dataset_id: UUID
    rule_set_id: UUID
    request: SimulationRequest
    result: StoredResult
    created_at: datetime
    persisted: Literal[True] = True
