"""Tests for the pipeline architecture."""

import pytest

from app.pipeline.base import PipelineStage, Pipeline
from app.pipeline.context import create_context
from app.pipeline.registry import StageRegistry
from app.schemas.pipeline import PipelineContext


class AddTitleStage(PipelineStage):
    """Test stage that sets the document title."""

    name = "add_title"

    async def execute(self, context: PipelineContext) -> PipelineContext:
        context.document.title = "Test Title"
        return context


class AddAbstractStage(PipelineStage):
    """Test stage that sets the document abstract."""

    name = "add_abstract"

    async def execute(self, context: PipelineContext) -> PipelineContext:
        context.document.abstract = "Test abstract text."
        return context


class SkippableStage(PipelineStage):
    """Test stage that always skips."""

    name = "skippable"

    async def should_skip(self, context: PipelineContext) -> bool:
        return True

    async def execute(self, context: PipelineContext) -> PipelineContext:
        context.document.title = "Should Not Appear"
        return context


class FailingStage(PipelineStage):
    """Test stage that raises an exception."""

    name = "failing"

    async def execute(self, context: PipelineContext) -> PipelineContext:
        msg = "Intentional test failure"
        raise RuntimeError(msg)


@pytest.mark.anyio
async def test_pipeline_executes_stages_in_order():
    """Pipeline should execute stages sequentially."""
    pipeline = Pipeline(name="test")
    pipeline.add_stage(AddTitleStage())
    pipeline.add_stage(AddAbstractStage())

    context = create_context()
    result = await pipeline.run(context)

    assert result.success is True
    assert result.document.title == "Test Title"
    assert result.document.abstract == "Test abstract text."
    assert "add_title" in result.timings
    assert "add_abstract" in result.timings


@pytest.mark.anyio
async def test_pipeline_skips_stages():
    """Pipeline should skip stages that return True from should_skip."""
    pipeline = Pipeline(name="test_skip")
    pipeline.add_stage(SkippableStage())
    pipeline.add_stage(AddTitleStage())

    context = create_context()
    result = await pipeline.run(context)

    assert result.success is True
    assert result.document.title == "Test Title"
    assert "skippable" not in result.timings


@pytest.mark.anyio
async def test_pipeline_records_errors():
    """Pipeline should record errors from failing stages."""
    pipeline = Pipeline(name="test_fail")
    pipeline.add_stage(FailingStage())
    pipeline.add_stage(AddTitleStage())

    context = create_context()
    result = await pipeline.run(context)

    assert result.success is False
    assert len(result.errors) == 1
    assert "Intentional test failure" in result.errors[0]
    # Next stage should still execute.
    assert result.document.title == "Test Title"


@pytest.mark.anyio
async def test_pipeline_method_chaining():
    """Pipeline.add_stage should support method chaining."""
    pipeline = (
        Pipeline(name="chain")
        .add_stage(AddTitleStage())
        .add_stage(AddAbstractStage())
    )
    assert len(pipeline.stages) == 2


def test_stage_registry():
    """StageRegistry should register and retrieve stages."""
    registry = StageRegistry()
    registry.register("add_title", AddTitleStage)
    registry.register("add_abstract", AddAbstractStage)

    assert "add_title" in registry
    assert "add_abstract" in registry
    assert registry.registered_stages == ["add_abstract", "add_title"]

    stage = registry.get("add_title")
    assert isinstance(stage, AddTitleStage)


def test_stage_registry_build_pipeline():
    """StageRegistry should build a pipeline from stage names."""
    registry = StageRegistry()
    registry.register("add_title", AddTitleStage)
    registry.register("add_abstract", AddAbstractStage)

    pipeline = registry.build_pipeline("my_pipeline", ["add_title", "add_abstract"])
    assert len(pipeline.stages) == 2
    assert pipeline.name == "my_pipeline"


def test_stage_registry_missing_stage():
    """StageRegistry should raise KeyError for unregistered stages."""
    registry = StageRegistry()
    with pytest.raises(KeyError, match="not found"):
        registry.get("nonexistent")
