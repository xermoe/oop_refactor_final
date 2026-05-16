"""
Defines the Trainer entity representing a fitness-center trainer.

Classes:
    Trainer - stores trainer identity, specialty, and weekly schedule
"""

from base import Person


class Trainer(Person):
    """
    Represents a fitness-center trainer.

    INHERITANCE: extends Person for shared id/name handling.
    ENCAPSULATION: schedule is stored privately; replace_schedule() and
    add_to_schedule() are the only controlled mutators.
    """

    def __init__(self, trainer_id: int, name: str, specialty: str) -> None:
        super().__init__(trainer_id, name)
        self._specialty: str = specialty
        self._schedule: list[str] = []

    # ------------------------------------------------------------------ #
    # Properties                                                           #
    # ------------------------------------------------------------------ #

    @property
    def specialty(self) -> str:
        return self._specialty

    @property
    def schedule(self) -> list[str]:
        """Return a copy of the schedule to prevent external mutation."""
        return list(self._schedule)

    # ------------------------------------------------------------------ #
    # Mutators                                                             #
    # ------------------------------------------------------------------ #

    def replace_schedule(self, new_slots: list[str]) -> None:
        """Replace the entire schedule with new_slots."""
        self._schedule = list(new_slots)

    def add_to_schedule(self, new_slots: list[str]) -> None:
        """Append additional time slots to the existing schedule."""
        self._schedule.extend(new_slots)

    # ------------------------------------------------------------------ #
    # Display                                                              #
    # ------------------------------------------------------------------ #

    def display_info(self, verbose: bool = True) -> None:
        if verbose:
            schedule_str = (
                ", ".join(self._schedule) if self._schedule else "No availability"
            )
            print(
                f"[{self._id}] {self._name} - {self._specialty} "
                f"(Schedule: {schedule_str})"
            )
        else:
            print(f"[{self._id}] {self._name}")