"""Canonical document models for Journal Converter 3.0."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _utcnow() -> datetime:
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


class BoundingBox(BaseModel):
    """A rectangular area on a page."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    page_number: int = Field(default=1, ge=1)
    x0: float = Field(default=0.0)
    y0: float = Field(default=0.0)
    x1: float = Field(default=0.0)
    y1: float = Field(default=0.0)


class ConfidenceScore(BaseModel):
    """Confidence attached to a field or extraction."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    field_name: str
    score: float = Field(..., ge=0.0, le=1.0)
    source: str = ""
    origin: str = ""
    rationale: str | None = None
    evidence: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_utcnow)


class SourceMetadata(BaseModel):
    """Metadata about the original uploaded file."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    filename: str = ""
    content_type: str = ""
    file_size_bytes: int | None = Field(default=None, ge=0)
    file_path: str | None = None
    checksum: str | None = None
    page_count: int | None = Field(default=None, ge=0)
    language: str | None = None
    created_at: datetime = Field(default_factory=_utcnow)


class ProcessingStepMetadata(BaseModel):
    """Metadata for one processing step."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    stage_name: str
    status: Literal["pending", "running", "completed", "skipped", "failed"] = "pending"
    adapter_name: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    duration_ms: float | None = Field(default=None, ge=0.0)
    confidence: ConfidenceScore | None = None
    message: str | None = None
    notes: list[str] = Field(default_factory=list)


class ProcessingMetadata(BaseModel):
    """Metadata for a processing run."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    pipeline_name: str = ""
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    started_at: datetime = Field(default_factory=_utcnow)
    finished_at: datetime | None = None
    duration_ms: float | None = Field(default=None, ge=0.0)
    stages: list[ProcessingStepMetadata] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class DocumentMetadata(BaseModel):
    """High-level document metadata."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    source: SourceMetadata = Field(default_factory=SourceMetadata)
    source_format: str | None = None
    journal: str | None = None
    language: str | None = None
    page_count: int | None = Field(default=None, ge=0)
    created_at: datetime = Field(default_factory=_utcnow)
    modified_at: datetime | None = None
    extra: dict[str, str] = Field(default_factory=dict)


class Author(BaseModel):
    """A document author."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    name: str = ""
    email: str | None = None
    affiliations: list[str] = Field(default_factory=list)
    orcid: str | None = None
    is_corresponding: bool = False


class Affiliation(BaseModel):
    """An author affiliation."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    name: str = ""
    department: str | None = None
    institution: str | None = None
    address: str | None = None
    country: str | None = None


class Paragraph(BaseModel):
    """A paragraph of text."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    text: str = ""
    page_number: int | None = Field(default=None, ge=1)
    confidence: ConfidenceScore | None = None
    origin: str = ""
    bounding_box: BoundingBox | None = None


class ListItem(BaseModel):
    """A list item."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    text: str = ""
    level: int = Field(default=1, ge=1)
    ordered: bool = False
    children: list["ListItem"] = Field(default_factory=list)
    confidence: ConfidenceScore | None = None
    origin: str = ""


class DocumentList(BaseModel):
    """A list structure in the document."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    title: str | None = None
    items: list[ListItem] = Field(default_factory=list)


class Section(BaseModel):
    """A hierarchical document section."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    heading: str = ""
    level: int = Field(default=1, ge=1, le=6)
    paragraphs: list[Paragraph] = Field(default_factory=list)
    subsections: list["Section"] = Field(default_factory=list)
    confidence: ConfidenceScore | None = None
    origin: str = ""


class Figure(BaseModel):
    """A figure extracted from the document."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: str = ""
    caption: str = ""
    page_number: int | None = Field(default=None, ge=1)
    image_path: str | None = None
    bounding_box: BoundingBox | None = None
    confidence: ConfidenceScore | None = None
    origin: str = ""


class Table(BaseModel):
    """A table extracted from the document."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: str = ""
    caption: str = ""
    page_number: int | None = Field(default=None, ge=1)
    headers: list[str] = Field(default_factory=list)
    rows: list[list[str]] = Field(default_factory=list)
    bounding_box: BoundingBox | None = None
    confidence: ConfidenceScore | None = None
    origin: str = ""


class Equation(BaseModel):
    """A mathematical equation."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: str = ""
    latex: str = ""
    label: str | None = None
    page_number: int | None = Field(default=None, ge=1)
    confidence: ConfidenceScore | None = None
    origin: str = ""


class Reference(BaseModel):
    """A bibliographic reference."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: str = ""
    raw_text: str = ""
    authors: list[str] = Field(default_factory=list)
    title: str = ""
    journal: str | None = None
    year: int | None = None
    volume: str | None = None
    pages: str | None = None
    doi: str | None = None
    url: str | None = None
    confidence: ConfidenceScore | None = None
    origin: str = ""


class Footnote(BaseModel):
    """A footnote."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    text: str = ""
    reference: str | None = None
    page_number: int | None = Field(default=None, ge=1)
    confidence: ConfidenceScore | None = None
    origin: str = ""


class AppendixEntry(BaseModel):
    """An appendix entry."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    heading: str = ""
    content: str = ""
    confidence: ConfidenceScore | None = None
    origin: str = ""


class Acknowledgement(BaseModel):
    """An acknowledgement entry."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    text: str = ""
    confidence: ConfidenceScore | None = None
    origin: str = ""


class PageInformation(BaseModel):
    """Structural metadata for a page."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    page_number: int = Field(default=1, ge=1)
    width: float | None = Field(default=None, ge=0.0)
    height: float | None = Field(default=None, ge=0.0)
    header_text: str | None = None
    footer_text: str | None = None


class RawPage(BaseModel):
    """A raw page from a source document."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    page_number: int = Field(default=1, ge=1)
    text: str = ""
    confidence: ConfidenceScore | None = None
    origin: str = "reader"


class RawDocument(BaseModel):
    """Reader output before layout and semantic analysis."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    source: SourceMetadata = Field(default_factory=SourceMetadata)
    pages: list[RawPage] = Field(default_factory=list)
    text: str = ""
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    processing_metadata: ProcessingMetadata = Field(default_factory=ProcessingMetadata)
    confidence: ConfidenceScore | None = None

    @field_validator("text")
    @classmethod
    def _normalize_text(cls, value: str) -> str:
        return value or ""


class LayoutElement(BaseModel):
    """A visually detected page element."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    element_type: str = ""
    text: str = ""
    page_number: int = Field(default=1, ge=1)
    bounding_box: BoundingBox | None = None
    confidence: ConfidenceScore | None = None
    origin: str = "layout"


class LayoutPage(BaseModel):
    """A page enriched with layout detection results."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    page_number: int = Field(default=1, ge=1)
    width: float | None = Field(default=None, ge=0.0)
    height: float | None = Field(default=None, ge=0.0)
    elements: list[LayoutElement] = Field(default_factory=list)


class LayoutDocument(BaseModel):
    """Layout analysis output."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    source: SourceMetadata = Field(default_factory=SourceMetadata)
    raw_document: RawDocument = Field(default_factory=RawDocument)
    pages: list[LayoutPage] = Field(default_factory=list)
    elements: list[LayoutElement] = Field(default_factory=list)
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    processing_metadata: ProcessingMetadata = Field(default_factory=ProcessingMetadata)
    confidence: ConfidenceScore | None = None


class SemanticElement(BaseModel):
    """A semantically classified content item."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    semantic_type: str = ""
    text: str = ""
    page_number: int | None = Field(default=None, ge=1)
    bounding_box: BoundingBox | None = None
    confidence: ConfidenceScore | None = None
    origin: str = "semantic"


class SemanticDocument(BaseModel):
    """Semantic analysis output."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    source: SourceMetadata = Field(default_factory=SourceMetadata)
    raw_document: RawDocument = Field(default_factory=RawDocument)
    layout_document: LayoutDocument = Field(default_factory=LayoutDocument)
    elements: list[SemanticElement] = Field(default_factory=list)
    title_candidates: list[str] = Field(default_factory=list)
    abstract_candidates: list[str] = Field(default_factory=list)
    keyword_candidates: list[str] = Field(default_factory=list)
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    processing_metadata: ProcessingMetadata = Field(default_factory=ProcessingMetadata)
    confidence: ConfidenceScore | None = None


class Document(BaseModel):
    """Canonical document exchanged across the application."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_filename: str = ""
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    title: str = ""
    subtitle: str = ""
    authors: list[Author] = Field(default_factory=list)
    affiliations: list[Affiliation] = Field(default_factory=list)
    corresponding_author: str = ""
    orcid: str = ""
    abstract: str = ""
    keywords: list[str] = Field(default_factory=list)
    sections: list[Section] = Field(default_factory=list)
    paragraphs: list[Paragraph] = Field(default_factory=list)
    lists: list[DocumentList] = Field(default_factory=list)
    figures: list[Figure] = Field(default_factory=list)
    figure_captions: list[str] = Field(default_factory=list)
    tables: list[Table] = Field(default_factory=list)
    table_captions: list[str] = Field(default_factory=list)
    equations: list[Equation] = Field(default_factory=list)
    references: list[Reference] = Field(default_factory=list)
    footnotes: list[Footnote] = Field(default_factory=list)
    appendix: list[AppendixEntry] = Field(default_factory=list)
    acknowledgements: list[Acknowledgement] = Field(default_factory=list)
    page_information: list[PageInformation] = Field(default_factory=list)
    confidence_scores: list[ConfidenceScore] = Field(default_factory=list)
    processing_metadata: ProcessingMetadata = Field(default_factory=ProcessingMetadata)
    raw_text: str = ""

    def add_confidence(self, confidence: ConfidenceScore) -> None:
        """Record a confidence score."""
        self.confidence_scores.append(confidence)

    @property
    def primary_title(self) -> str:
        """Return the canonical title."""
        return self.title


Section.model_rebuild()
ListItem.model_rebuild()

