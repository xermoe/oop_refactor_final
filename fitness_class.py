"""
Defines the FitnessClass entity representing a single scheduled class.

Classes:
    FitnessClass - holds class metadata and manages its enrollment roster
"""

from base import Manageable
from member import Member


class FitnessClass(Manageable):
    """
    Represents a single scheduled fitness class.

    ENCAPSULATION: enrolled member ids are held privately; the public API
    (enroll / is_full / roster) controls how callers interact with the data.
    """

    VALID_DIFFICULTIES = ("beginner", "intermediate", "advanced")

    def __init__(self, class_id: int, name: str, difficulty: str, capacity: int) -> None:
        self._id: int = class_id
        self._name: str = name
        self._difficulty: str = difficulty
        self._capacity: int = capacity
        self._enrolled_ids: list[int] = []      # private enrollment list

    # ------------------------------------------------------------------ #
    # Properties                                                           #
    # ------------------------------------------------------------------ #

    @property
    def entity_id(self) -> int:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def difficulty(self) -> str:
        return self._difficulty

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def enrolled_count(self) -> int:
        return len(self._enrolled_ids)

    @property
    def roster(self) -> list[int]:
        """Return a copy of enrolled member ids (prevents external mutation)."""
        return list(self._enrolled_ids)

    # ------------------------------------------------------------------ #
    # Enrollment logic                                                     #
    # ------------------------------------------------------------------ #

    def is_full(self) -> bool:
        return self.enrolled_count >= self._capacity

    def is_enrolled(self, member_id: int) -> bool:
        return member_id in self._enrolled_ids

    def enroll(self, member: Member) -> bool:
        """
        Attempt to enroll a member. Returns True on success, False otherwise.
        Validates: class not full, member active, not already enrolled.
        """
        if self.is_full():
            print("Class is full.")
            return False
        if not member.active:
            print("Cannot enroll an inactive member.")
            return False
        if self.is_enrolled(member.entity_id):
            print("Member is already enrolled in this class.")
            return False

        self._enrolled_ids.append(member.entity_id)
        return True

    # ------------------------------------------------------------------ #
    # Display                                                              #
    # ------------------------------------------------------------------ #

    def display_info(self, verbose: bool = True) -> None:
        if verbose:
            print(
                f"[{self._id}] {self._name} "
                f"({self._difficulty}, capacity {self._capacity}, "
                f"enrolled {self.enrolled_count})"
            )
        else:
            print(f"[{self._id}] {self._name}")