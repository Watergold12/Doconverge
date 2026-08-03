"""
Pipeline schemas.

Data structures for the processing pipeline context and results.
"""

from typing import Any

from pydantic import BaseModel, Field

from app.document import Document


class PipelineContext(BaseModel):
    """
    Carries state through the processing pipeline.

    Each pipeline stage receives the context, reads/modifies it, and passes
    it to the next stage. The context accumulates the document, metadata,
    errors, and timing data as it flows through stages.
    """

    document: Document = Field(
        default_factory=Document,
        description="The document being processed.",
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary metadata accumulated during processing.",
    )
    errors: list[str] = Field(
        default_factory=list,
        description="Errors encountered during processing.",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="Non-fatal warnings from processing stages.",
    )
    timings: dict[str, float] = Field(
        default_factory=dict,
        description="Execution time (ms) for each pipeline stage.",
    )
    stage_results: dict[str, Any] = Field(
        default_factory=dict,
        description="Per-stage output data for downstream stages to consume.",
    )

    @property
    def has_errors(self) -> bool:
        """Check if any errors have been recorded."""
        return len(self.errors) > 0


class PipelineResult(BaseModel):
    """Final output of a pipeline execution."""

    success: bool = Field(..., description="Whether the pipeline completed without errors.")
    document: Document = Field(
        default_factory=Document,
        description="The processed document.",
    )
    errors: list[str] = Field(default_factory=list, description="Errors from the pipeline.")
    warnings: list[str] = Field(default_factory=list, description="Warnings from the pipeline.")
    timings: dict[str, float] = Field(default_factory=dict, description="Stage timing data.")
    total_duration_ms: float = Field(default=0.0, description="Total pipeline duration in ms.")
