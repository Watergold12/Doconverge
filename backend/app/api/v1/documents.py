"""
Document endpoints — upload, convert, validate, analyze.

All endpoints return 501 Not Implemented placeholders. They demonstrate
the routing structure and dependency injection pattern for future
implementors to follow.
"""

from fastapi import APIRouter, Depends, UploadFile, File

from app.core.dependencies import (
    get_document_service,
    get_conversion_service,
    get_validation_service,
    get_ai_service,
)
from app.schemas.common import APIResponse
from app.services.document_service import DocumentService
from app.services.conversion_service import ConversionService
from app.services.validation_service import ValidationService
from app.services.ai_service import AIService

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post(
    "/upload",
    response_model=APIResponse[dict],
    summary="Upload a document",
    description="Upload an academic journal document for processing.",
    status_code=201,
)
async def upload_document(
    file: UploadFile = File(..., description="The document file to upload."),
    service: DocumentService = Depends(get_document_service),
) -> APIResponse[dict]:
    """
    Upload a document.

    Accepts a file upload, validates the file type, stores it, and
    creates a document record. Returns the document ID for subsequent
    operations.
    """
    content = await file.read()
    result = await service.upload(
        filename=file.filename or "unknown",
        content=content,
        content_type=file.content_type or "application/octet-stream",
    )
    return APIResponse(
        success=True,
        message="Document uploaded successfully.",
        data=result,
    )


@router.post(
    "/convert",
    response_model=APIResponse[dict],
    summary="Convert a document",
    description="Convert a document to a target journal template/format.",
)
async def convert_document(
    document_id: str,
    target_template: str | None = None,
    output_format: str | None = None,
    service: ConversionService = Depends(get_conversion_service),
) -> APIResponse[dict]:
    """
    Convert a document.

    Runs the document through the processing pipeline with the specified
    template and output format.
    """
    result = await service.convert(
        document_id=document_id,
        target_template=target_template,
        output_format=output_format,
    )
    return APIResponse(
        success=True,
        message="Document converted successfully.",
        data=result,
    )


@router.post(
    "/validate",
    response_model=APIResponse[dict],
    summary="Validate a document",
    description="Run validation checks on a document.",
)
async def validate_document(
    document_id: str,
    service: ValidationService = Depends(get_validation_service),
) -> APIResponse[dict]:
    """
    Validate a document.

    Runs all registered validators against the document and returns
    aggregated results.
    """
    result = await service.validate(document_id=document_id)
    return APIResponse(
        success=True,
        message="Document validated.",
        data=result,
    )


@router.post(
    "/analyze",
    response_model=APIResponse[dict],
    summary="Analyze a document with AI",
    description="Run AI-powered analysis on a document.",
)
async def analyze_document(
    document_id: str,
    analysis_type: str | None = None,
    service: AIService = Depends(get_ai_service),
) -> APIResponse[dict]:
    """
    Analyze a document using AI.

    Dispatches the document to the configured AI model for analysis.
    """
    result = await service.analyze(
        document_id=document_id,
        analysis_type=analysis_type,
    )
    return APIResponse(
        success=True,
        message="Document analysis complete.",
        data=result,
    )
