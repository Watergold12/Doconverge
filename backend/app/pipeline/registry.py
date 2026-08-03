"""
Pipeline stage registry.

Enables dynamic stage discovery and pipeline construction from configuration.

Extension Points:
    - Register new stages at startup via ``StageRegistry.register()``.
    - Build pipelines from config files by looking up stages by name.
"""

import logging
from typing import Callable

from app.pipeline.base import PipelineStage, Pipeline

logger = logging.getLogger(__name__)

# Type alias for a stage factory (callable that returns a PipelineStage).
StageFactory = Callable[[], PipelineStage]


class StageRegistry:
    """
    Registry for pipeline stage factories.

    Stages register themselves by name. Pipelines can be dynamically
    assembled by resolving stage names to their factories.

    Usage::

        registry = StageRegistry()
        registry.register("parser", ParserStage)

        pipeline = registry.build_pipeline("my_pipeline", ["parser", "validator"])
    """

    def __init__(self) -> None:
        self._factories: dict[str, StageFactory] = {}

    def register(self, name: str, factory: StageFactory) -> None:
        """
        Register a stage factory.

        Args:
            name: Unique name for the stage.
            factory: Callable that returns a ``PipelineStage`` instance.
        """
        if name in self._factories:
            logger.warning(f"StageRegistry: overwriting stage '{name}'")
        self._factories[name] = factory
        logger.info(f"StageRegistry: registered stage '{name}'")

    def unregister(self, name: str) -> None:
        """Remove a stage from the registry."""
        self._factories.pop(name, None)

    def get(self, name: str) -> PipelineStage:
        """
        Instantiate a stage by name.

        Args:
            name: Registered stage name.

        Returns:
            A new ``PipelineStage`` instance.

        Raises:
            KeyError: If the stage name is not registered.
        """
        if name not in self._factories:
            available = ", ".join(sorted(self._factories.keys())) or "(none)"
            msg = f"Stage '{name}' not found. Available: {available}"
            raise KeyError(msg)
        return self._factories[name]()

    def build_pipeline(self, pipeline_name: str, stage_names: list[str]) -> Pipeline:
        """
        Build a pipeline from a list of stage names.

        Args:
            pipeline_name: Name for the new pipeline.
            stage_names: Ordered list of registered stage names.

        Returns:
            A ``Pipeline`` with the requested stages.
        """
        pipeline = Pipeline(name=pipeline_name)
        for stage_name in stage_names:
            stage = self.get(stage_name)
            pipeline.add_stage(stage)
        return pipeline

    @property
    def registered_stages(self) -> list[str]:
        """List all registered stage names."""
        return sorted(self._factories.keys())

    def __contains__(self, name: str) -> bool:
        return name in self._factories
