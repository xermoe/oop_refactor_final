"""
Abstract base classes that define the core contracts for all entities
managed by the Campus Fitness Center system.

Classes:
    Manageable  - interface requiring entity_id and display_info()
    Person      - abstract person with shared id/name fields
"""

from abc import ABC, abstractmethod


class Manageable(ABC):
    """
    Abstract interface that every entity managed by the system must implement.

    Enforces a common contract: every entity must be able to display itself
    and be identified by a unique integer id. Concrete subclasses supply the
    details — callers never need to know which subclass they're working with.
    """

    @abstractmethod
    def display_info(self, verbose: bool = True) -> None:
        """Print a human-readable representation of the entity."""
        ...

    @property
    @abstractmethod
    def entity_id(self) -> int:
        """Return the unique integer identifier for this entity."""
        ...


class Person(Manageable, ABC):
    """
    Abstract base class for any person in the system.

    ENCAPSULATION: name is stored as a private attribute and exposed through
    a read-only property so callers cannot overwrite it accidentally.

    INHERITANCE: Member and Trainer both inherit this common 'person' structure
    instead of duplicating name/id logic in each class.
    """

    def __init__(self, person_id: int, name: str) -> None:
        self._id: int = person_id       # private: only subclasses should access
        self._name: str = name

    @property
    def entity_id(self) -> int:
        return self._id

    @property
    def name(self) -> str:
        return self._name