"""
Generic, type-agnostic collection for any Manageable entity.

Classes:
    Repository - wraps a list, manages auto-incrementing ids, and
                 exposes add / find / all as the only public interface
"""

from base import Manageable


class Repository:
    """
    Generic, type-agnostic container for Manageable entities.

    ABSTRACTION: hides list management (append, linear search) behind a
    clean interface. Manager classes call find() / add() / all() without
    caring about how items are stored internally.

    If the backing store were ever changed (e.g. to a database), only
    this class would need to change.
    """

    def __init__(self) -> None:
        self._items: list[Manageable] = []
        self._next_id: int = 1

    def next_id(self) -> int:
        """Return (and consume) the next available auto-increment id."""
        current = self._next_id
        self._next_id += 1
        return current

    def add(self, item: Manageable) -> None:
        """Append an entity to the collection."""
        self._items.append(item)

    def all(self) -> list[Manageable]:
        """Return a shallow copy of all stored entities."""
        return list(self._items)

    def find(self, entity_id: int):
        """Return the entity with the given id, or None if not found."""
        for item in self._items:
            if item.entity_id == entity_id:
                return item
        return None

    def is_empty(self) -> bool:
        return len(self._items) == 0