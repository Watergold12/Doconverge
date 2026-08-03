"""
Base service class.

All services inherit from ``BaseService`` to get consistent logging,
settings access, and a uniform initialization pattern.
"""

import logging
from abc import ABC

from app.core.config import Settings


class BaseService(ABC):
    """
    Abstract base class for all services.

    Provides a logger and settings reference. Services should focus on
    orchestrating domain logic by composing parsers, processors,
    validators, and other components.

    To implement a new service:
        1. Subclass ``BaseService``.
        2. Inject additional dependencies via ``__init__``.
        3. Implement domain methods.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._logger = logging.getLogger(self.__class__.__qualname__)

    @property
    def settings(self) -> Settings:
        """Access application settings."""
        return self._settings

    @property
    def logger(self) -> logging.Logger:
        """Access the service's logger."""
        return self._logger
