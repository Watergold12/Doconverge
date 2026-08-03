"""Builder for the canonical document model."""

from __future__ import annotations

import logging
import uuid

from app.document.models import (
    Acknowledgement,
    AppendixEntry,
    Document,
    DocumentList,
    DocumentMetadata,
    Equation,
    Figure,
    Footnote,
    LayoutDocument,
    PageInformation,
    Paragraph,
    ProcessingMetadata,
    RawDocument,
    Reference,
    Section,
    SemanticDocument,
    SourceMetadata,
    Table,
)

logger = logging.getLogger(__name__)


class DocumentBuilder:
    """Build a canonical document from the intermediate analysis models."""

    def build(
        self,
        raw_document: RawDocument | None = None,
        layout_document: LayoutDocument | None = None,
        semantic_document: SemanticDocument | None = None,
    ) -> Document:
        """Build the canonical document."""
        logger.info("DocumentBuilder: building canonical document")

        resolved_raw = raw_document or self._resolve_raw_document(layout_document, semantic_document)
        resolved_layout = layout_document or self._resolve_layout_document(semantic_document)
        resolved_semantic = semantic_document or self._resolve_semantic_document(
            resolved_raw,
            resolved_layout,
        )

        document = Document(
            id=str(uuid.uuid4()),
            source_filename=self._source_filename(resolved_raw, resolved_semantic),
            metadata=self._build_metadata(resolved_raw, resolved_layout, resolved_semantic),
            title=self._first_text(resolved_semantic.title_candidates, resolved_raw.text if resolved_raw else ""),
            abstract=self._first_text(resolved_semantic.abstract_candidates),
            keywords=list(resolved_semantic.keyword_candidates),
            sections=self._build_sections(resolved_semantic),
            paragraphs=self._build_paragraphs(resolved_semantic),
            lists=self._build_lists(resolved_semantic),
            figures=self._build_figures(resolved_semantic),
            tables=self._build_tables(resolved_semantic),
            equations=self._build_equations(resolved_semantic),
            references=self._build_references(resolved_semantic),
            footnotes=self._build_footnotes(resolved_semantic),
            appendix=self._build_appendix(resolved_semantic),
            acknowledgements=self._build_acknowledgements(resolved_semantic),
            page_information=self._build_page_information(resolved_raw, resolved_layout),
            confidence_scores=self._collect_confidence_scores(
                resolved_raw,
                resolved_layout,
                resolved_semantic,
            ),
            processing_metadata=self._merge_processing_metadata(
                resolved_raw,
                resolved_layout,
                resolved_semantic,
            ),
            raw_text=resolved_raw.text if resolved_raw else "",
        )
        logger.info(
            "DocumentBuilder: canonical document built",
            extra={"document_id": document.id, "source_filename": document.source_filename},
        )
        return document

    def _resolve_raw_document(
        self,
        layout_document: LayoutDocument | None,
        semantic_document: SemanticDocument | None,
    ) -> RawDocument | None:
        """Resolve a raw document from downstream inputs."""
        if semantic_document is not None:
            return semantic_document.raw_document
        if layout_document is not None:
            return layout_document.raw_document
        return None

    def _resolve_layout_document(
        self,
        semantic_document: SemanticDocument | None,
    ) -> LayoutDocument | None:
        """Resolve a layout document from downstream inputs."""
        if semantic_document is not None:
            return semantic_document.layout_document
        return None

    def _resolve_semantic_document(
        self,
        raw_document: RawDocument | None,
        layout_document: LayoutDocument | None,
    ) -> SemanticDocument:
        """Create a minimal semantic document when one is not supplied."""
        source = self._merge_source(raw_document, layout_document)
        return SemanticDocument(
            source=source,
            raw_document=raw_document or RawDocument(source=source),
            layout_document=layout_document or LayoutDocument(source=source),
            metadata=self._build_metadata(raw_document, layout_document, None),
            processing_metadata=self._merge_processing_metadata(raw_document, layout_document, None),
        )

    def _source_filename(
        self,
        raw_document: RawDocument | None,
        semantic_document: SemanticDocument | None,
    ) -> str:
        """Return the most specific source filename available."""
        if raw_document is not None and raw_document.source.filename:
            return raw_document.source.filename
        if semantic_document is not None:
            return semantic_document.source.filename
        return ""

    def _merge_source(
        self,
        raw_document: RawDocument | None,
        layout_document: LayoutDocument | None,
    ) -> SourceMetadata:
        """Merge source metadata from available inputs."""
        if raw_document is not None:
            return raw_document.source
        if layout_document is not None:
            return layout_document.source
        return SourceMetadata()

    def _build_metadata(
        self,
        raw_document: RawDocument | None,
        layout_document: LayoutDocument | None,
        semantic_document: SemanticDocument | None,
    ) -> DocumentMetadata:
        """Merge metadata from the available document layers."""
        metadata = DocumentMetadata()
        for source_metadata in (
            raw_document.metadata if raw_document is not None else None,
            layout_document.metadata if layout_document is not None else None,
            semantic_document.metadata if semantic_document is not None else None,
        ):
            if source_metadata is None:
                continue
            if source_metadata.source.filename and not metadata.source.filename:
                metadata.source = source_metadata.source
            if source_metadata.source_format is not None:
                metadata.source_format = source_metadata.source_format
            if source_metadata.journal is not None:
                metadata.journal = source_metadata.journal
            if source_metadata.language is not None:
                metadata.language = source_metadata.language
            if source_metadata.page_count is not None:
                metadata.page_count = source_metadata.page_count
            if source_metadata.modified_at is not None:
                metadata.modified_at = source_metadata.modified_at
            metadata.extra.update(source_metadata.extra)
        if metadata.page_count is None:
            metadata.page_count = metadata.source.page_count
        if metadata.language is None:
            metadata.language = metadata.source.language
        return metadata

    def _merge_processing_metadata(
        self,
        raw_document: RawDocument | None,
        layout_document: LayoutDocument | None,
        semantic_document: SemanticDocument | None,
    ) -> ProcessingMetadata:
        """Combine processing metadata from the available inputs."""
        processing = ProcessingMetadata()
        for source in (
            raw_document.processing_metadata if raw_document is not None else None,
            layout_document.processing_metadata if layout_document is not None else None,
            semantic_document.processing_metadata if semantic_document is not None else None,
        ):
            if source is None:
                continue
            if not processing.pipeline_name and source.pipeline_name:
                processing.pipeline_name = source.pipeline_name
            if source.started_at < processing.started_at:
                processing.started_at = source.started_at
            if source.finished_at is not None:
                processing.finished_at = source.finished_at
            if source.duration_ms is not None:
                processing.duration_ms = (processing.duration_ms or 0.0) + source.duration_ms
            processing.stages.extend(source.stages)
            for note in source.notes:
                if note not in processing.notes:
                    processing.notes.append(note)
        return processing

    def _collect_confidence_scores(
        self,
        raw_document: RawDocument | None,
        layout_document: LayoutDocument | None,
        semantic_document: SemanticDocument | None,
    ) -> list:
        """Collect confidence scores from the upstream layers."""
        scores = []
        for candidate in (
            raw_document.confidence if raw_document is not None else None,
            layout_document.confidence if layout_document is not None else None,
            semantic_document.confidence if semantic_document is not None else None,
        ):
            if candidate is not None:
                scores.append(candidate)
        return scores

    def _build_sections(self, semantic_document: SemanticDocument | None) -> list[Section]:
        """Build sections from semantic elements."""
        if semantic_document is None:
            return []
        sections: list[Section] = []
        current_section: Section | None = None
        for element in semantic_document.elements:
            if element.semantic_type == "heading":
                current_section = Section(
                    heading=element.text,
                    confidence=element.confidence,
                    origin=element.origin,
                )
                sections.append(current_section)
                continue
            if current_section is not None and element.semantic_type == "paragraph":
                current_section.paragraphs.append(
                    Paragraph(
                        text=element.text,
                        page_number=element.page_number,
                        bounding_box=element.bounding_box,
                        confidence=element.confidence,
                        origin=element.origin,
                    )
                )
        return sections

    def _build_paragraphs(self, semantic_document: SemanticDocument | None) -> list[Paragraph]:
        """Build standalone paragraphs from semantic elements."""
        if semantic_document is None:
            return []
        return [
            Paragraph(
                text=element.text,
                page_number=element.page_number,
                bounding_box=element.bounding_box,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "paragraph"
        ]

    def _build_lists(self, semantic_document: SemanticDocument | None) -> list[DocumentList]:
        """Build lists from semantic elements."""
        if semantic_document is None:
            return []
        return [DocumentList() for element in semantic_document.elements if element.semantic_type == "list"]

    def _build_figures(self, semantic_document: SemanticDocument | None) -> list[Figure]:
        """Build figures from semantic elements."""
        if semantic_document is None:
            return []
        return [
            Figure(
                caption=element.text,
                page_number=element.page_number,
                bounding_box=element.bounding_box,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "figure"
        ]

    def _build_tables(self, semantic_document: SemanticDocument | None) -> list[Table]:
        """Build tables from semantic elements."""
        if semantic_document is None:
            return []
        return [
            Table(
                caption=element.text,
                page_number=element.page_number,
                bounding_box=element.bounding_box,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "table"
        ]

    def _build_equations(self, semantic_document: SemanticDocument | None) -> list[Equation]:
        """Build equations from semantic elements."""
        if semantic_document is None:
            return []
        return [
            Equation(
                latex=element.text,
                page_number=element.page_number,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "equation"
        ]

    def _build_references(self, semantic_document: SemanticDocument | None) -> list[Reference]:
        """Build references from semantic elements."""
        if semantic_document is None:
            return []
        return [
            Reference(
                raw_text=element.text,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "reference"
        ]

    def _build_footnotes(self, semantic_document: SemanticDocument | None) -> list[Footnote]:
        """Build footnotes from semantic elements."""
        if semantic_document is None:
            return []
        return [
            Footnote(
                text=element.text,
                page_number=element.page_number,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "footnote"
        ]

    def _build_appendix(self, semantic_document: SemanticDocument | None) -> list[AppendixEntry]:
        """Build appendix entries from semantic elements."""
        if semantic_document is None:
            return []
        return [
            AppendixEntry(
                heading=element.text,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "appendix"
        ]

    def _build_acknowledgements(self, semantic_document: SemanticDocument | None) -> list[Acknowledgement]:
        """Build acknowledgement entries from semantic elements."""
        if semantic_document is None:
            return []
        return [
            Acknowledgement(
                text=element.text,
                confidence=element.confidence,
                origin=element.origin,
            )
            for element in semantic_document.elements
            if element.semantic_type == "acknowledgement"
        ]

    def _build_page_information(
        self,
        raw_document: RawDocument | None,
        layout_document: LayoutDocument | None,
    ) -> list[PageInformation]:
        """Build page information from raw or layout pages."""
        if layout_document is not None and layout_document.pages:
            return [
                PageInformation(
                    page_number=page.page_number,
                    width=page.width,
                    height=page.height,
                )
                for page in layout_document.pages
            ]
        if raw_document is not None and raw_document.pages:
            return [PageInformation(page_number=page.page_number) for page in raw_document.pages]
        return []

    def _first_text(self, candidates: list[str], fallback: str = "") -> str:
        """Return the first non-empty text candidate."""
        for candidate in candidates:
            if candidate.strip():
                return candidate.strip()
        return fallback.strip()

