"""
Pipeline context factory.

Convenience functions for creating pipeline contexts.
"""

import uuid

from app.document import Document
from app.schemas.pipeline import PipelineContext


def create_context(
    document: Document | None = None,
    **metadata: object,
) -> PipelineContext:
    """
    Create a new pipeline context.

    Args:
        document: Optional pre-populated document.
        **metadata: Arbitrary metadata to attach to the context.

    Returns:
        A fresh ``PipelineContext`` ready for pipeline execution.
    """
    doc = document or Document(id=str(uuid.uuid4()))
    return PipelineContext(
        document=doc,
        metadata=dict(metadata),
    )
