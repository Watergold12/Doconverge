"""
Pipeline stage base class and orchestrator.

The pipeline is the central processing architecture. Each stage is a
``PipelineStage`` subclass that transforms a ``PipelineContext``.

Extension Points:
    - Subclass ``PipelineStage`` to add new processing stages.
    - Use ``Pipeline.add_stage()`` to insert stages at runtime.
    - Stages are executed in order; each receives the context from the previous.
"""

import abc
import logging
import time

from app.core.exceptions import PipelineError
from app.schemas.pipeline import PipelineContext, PipelineResult

logger = logging.getLogger(__name__)


class PipelineStage(abc.ABC):
    """
    Abstract base class for a processing pipeline stage.

    Each stage receives a ``PipelineContext``, performs its work, and returns
    the (possibly modified) context. Stages should be stateless and
    side-effect free where possible.

    To create a new stage:
        1. Subclass ``PipelineStage``.
        2. Set ``name`` to a unique identifier.
        3. Implement ``execute()``.
        4. Register with the ``StageRegistry`` or add directly to a ``Pipeline``.
    """

    name: str = "unnamed_stage"

    @abc.abstractmethod
    async def execute(self, context: PipelineContext) -> PipelineContext:
        """
        Execute this pipeline stage.

        Args:
            context: The current pipeline context.

        Returns:
            The modified pipeline context.

        Raises:
            PipelineError: If a non-recoverable error occurs.
        """
        ...

    async def should_skip(self, context: PipelineContext) -> bool:
        """
        Determine if this stage should be skipped.

        Override this to conditionally skip stages based on context state.
        Default behavior: never skip.
        """
        return False

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name={self.name!r})>"


class Pipeline:
    """
    Orchestrates the execution of ordered pipeline stages.

    Stages are executed sequentially. Each stage's output context becomes the
    next stage's input. Timing data is recorded for each stage.

    Usage::

        pipeline = Pipeline(name="document_processing")
        pipeline.add_stage(ParserStage())
        pipeline.add_stage(ValidatorStage())
        result = await pipeline.run(context)
    """

    def __init__(self, name: str = "default") -> None:
        self.name = name
        self._stages: list[PipelineStage] = []

    def add_stage(self, stage: PipelineStage) -> "Pipeline":
        """
        Add a stage to the end of the pipeline.

        Args:
            stage: The pipeline stage to append.

        Returns:
            Self for method chaining.
        """
        self._stages.append(stage)
        logger.debug(f"Pipeline '{self.name}': added stage '{stage.name}'")
        return self

    def insert_stage(self, index: int, stage: PipelineStage) -> "Pipeline":
        """
        Insert a stage at a specific position.

        Args:
            index: Position to insert at (0-indexed).
            stage: The pipeline stage to insert.

        Returns:
            Self for method chaining.
        """
        self._stages.insert(index, stage)
        logger.debug(f"Pipeline '{self.name}': inserted stage '{stage.name}' at index {index}")
        return self

    def remove_stage(self, name: str) -> "Pipeline":
        """
        Remove a stage by name.

        Args:
            name: The name of the stage to remove.

        Returns:
            Self for method chaining.
        """
        self._stages = [s for s in self._stages if s.name != name]
        return self

    @property
    def stages(self) -> list[PipelineStage]:
        """Get the ordered list of stages."""
        return list(self._stages)

    async def run(self, context: PipelineContext) -> PipelineResult:
        """
        Execute all pipeline stages in order.

        Args:
            context: The initial pipeline context.

        Returns:
            A ``PipelineResult`` summarizing the pipeline execution.
        """
        pipeline_start = time.perf_counter()
        logger.info(
            f"Pipeline '{self.name}': starting with {len(self._stages)} stages",
            extra={"stage": "pipeline_start"},
        )

        for stage in self._stages:
            # Check if stage should be skipped.
            if await stage.should_skip(context):
                logger.info(
                    f"Pipeline '{self.name}': skipping stage '{stage.name}'",
                    extra={"stage": stage.name},
                )
                continue

            # Execute stage with timing.
            stage_start = time.perf_counter()
            try:
                logger.info(
                    f"Pipeline '{self.name}': executing stage '{stage.name}'",
                    extra={"stage": stage.name},
                )
                context = await stage.execute(context)
                duration_ms = (time.perf_counter() - stage_start) * 1000
                context.timings[stage.name] = duration_ms
                logger.info(
                    f"Pipeline '{self.name}': stage '{stage.name}' completed",
                    extra={"stage": stage.name, "duration_ms": round(duration_ms, 2)},
                )

            except PipelineError:
                raise  # Let pipeline errors propagate.

            except Exception as exc:
                duration_ms = (time.perf_counter() - stage_start) * 1000
                context.timings[stage.name] = duration_ms
                error_msg = f"Stage '{stage.name}' failed: {exc}"
                context.errors.append(error_msg)
                logger.error(
                    error_msg,
                    extra={"stage": stage.name, "duration_ms": round(duration_ms, 2)},
                    exc_info=True,
                )
                # Continue to next stage — downstream stages can check context.errors.
                # Override this behavior by raising PipelineError in the stage.

        total_duration_ms = (time.perf_counter() - pipeline_start) * 1000

        result = PipelineResult(
            success=not context.has_errors,
            document=context.document,
            errors=context.errors,
            warnings=context.warnings,
            timings=context.timings,
            total_duration_ms=round(total_duration_ms, 2),
        )

        logger.info(
            f"Pipeline '{self.name}': finished (success={result.success})",
            extra={"stage": "pipeline_end", "duration_ms": round(total_duration_ms, 2)},
        )

        return result
