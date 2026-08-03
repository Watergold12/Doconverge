"""Tests for the canonical document model."""

from app.document import (
    ConfidenceScore,
    DocumentBuilder,
    LayoutDocument,
    LayoutPage,
    RawDocument,
    RawPage,
    SemanticDocument,
    SemanticElement,
)
from app.schemas.document import Document


def test_document_import_shim_points_to_canonical_model() -> None:
    """The legacy schema import should expose the canonical Document."""
    document = Document()

    assert document.id
    assert document.title == ""
    assert document.raw_text == ""


def test_document_builder_assembles_core_content() -> None:
    """DocumentBuilder should merge raw, layout, and semantic inputs."""
    raw_document = RawDocument(
        source={"filename": "sample.pdf", "content_type": "application/pdf"},
        text="Fallback title",
        pages=[RawPage(page_number=1, text="Page 1")],
    )
    layout_document = LayoutDocument(
        raw_document=raw_document,
        pages=[LayoutPage(page_number=1, width=595.0, height=842.0)],
    )
    semantic_document = SemanticDocument(
        raw_document=raw_document,
        layout_document=layout_document,
        title_candidates=["Detected Title"],
        abstract_candidates=["Detected Abstract"],
        keyword_candidates=["ml", "documents"],
        elements=[
            SemanticElement(
                semantic_type="heading",
                text="Introduction",
                confidence=ConfidenceScore(field_name="heading", score=0.95),
            ),
            SemanticElement(
                semantic_type="paragraph",
                text="This is the first paragraph.",
                page_number=1,
                confidence=ConfidenceScore(field_name="paragraph", score=0.91),
            ),
        ],
    )

    document = DocumentBuilder().build(
        raw_document=raw_document,
        layout_document=layout_document,
        semantic_document=semantic_document,
    )

    assert document.source_filename == "sample.pdf"
    assert document.title == "Detected Title"
    assert document.abstract == "Detected Abstract"
    assert document.keywords == ["ml", "documents"]
    assert len(document.sections) == 1
    assert document.sections[0].heading == "Introduction"
    assert document.sections[0].paragraphs[0].text == "This is the first paragraph."
    assert len(document.page_information) == 1
    assert document.page_information[0].page_number == 1
    assert len(document.confidence_scores) == 0

