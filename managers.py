"""
Business logic layer. Each manager owns a Repository and enforces the
rules for its domain. The UI layer calls managers; managers never call
UI code.

Classes:
    MemberManager   - add, deactivate, charge, pay members
    ClassManager    - create classes, enroll members (with polymorphic fee)
    TrainerManager  - add trainers, manage schedules
    ReportGenerator - aggregate summary across all three managers
"""

from repository import Repository
from member import Member, create_member
from fitness_class import FitnessClass
from trainer import Trainer


class MemberManager:
    """
    Encapsulates all member-related business operations.

    Owns a Repository of Members and enforces rules such as preventing
    double-deactivation, without leaking those rules into the UI layer.
    """

    def __init__(self) -> None:
        self._repo = Repository()

    # ------------------------------------------------------------------ #
    # Read-only access                                                     #
    # ------------------------------------------------------------------ #

    def all_members(self) -> list[Member]:
        return self._repo.all()             # type: ignore[return-value]

    def find(self, member_id: int) -> Member | None:
        return self._repo.find(member_id)   # type: ignore[return-value]

    # ------------------------------------------------------------------ #
    # Commands                                                             #
    # ------------------------------------------------------------------ #

    def add_member(self, name: str, membership_type: str) -> Member:
        """Create, store, and return a new Member of the correct subtype."""
        member_id = self._repo.next_id()
        member = create_member(member_id, name, membership_type)
        self._repo.add(member)
        print(f"Member added with id {member_id}")
        return member

    def deactivate(self, member_id: int) -> None:
        member = self.find(member_id)
        if member is None:
            print("Member not found.")
            return
        if not member.active:
            print("Member is already inactive.")
            return
        member.deactivate()
        print(f"Member {member.name} is now inactive.")

    def add_charge(self, member_id: int, amount: float) -> None:
        member = self.find(member_id)
        if member is None:
            print("Member not found.")
            return
        member.charge(amount)
        print(f"Added ${amount:.2f} to {member.name}'s balance.")

    def record_payment(self, member_id: int, amount: float) -> None:
        member = self.find(member_id)
        if member is None:
            print("Member not found.")
            return
        member.record_payment(amount)
        print(f"Recorded payment of ${amount:.2f} from {member.name}.")

    # ------------------------------------------------------------------ #
    # Display                                                              #
    # ------------------------------------------------------------------ #

    def list_members(self, verbose: bool = True) -> None:
        print("\n=== Members ===")
        if self._repo.is_empty():
            print("No members found.")
        for m in self.all_members():
            m.display_info(verbose)
        print()

    # ------------------------------------------------------------------ #
    # Aggregates (used by ReportGenerator)                                 #
    # ------------------------------------------------------------------ #

    def active_count(self) -> int:
        return sum(1 for m in self.all_members() if m.active)

    def total_balance(self) -> float:
        return sum(m.balance for m in self.all_members())


class ClassManager:
    """
    Encapsulates all fitness-class business operations including enrollment.

    Receives a MemberManager via dependency injection so it can look up
    members without accessing global state or internal data structures.
    """

    def __init__(self, member_manager: MemberManager) -> None:
        self._repo = Repository()
        self._member_manager = member_manager   # dependency injection

    # ------------------------------------------------------------------ #
    # Read-only access                                                     #
    # ------------------------------------------------------------------ #

    def all_classes(self) -> list[FitnessClass]:
        return self._repo.all()             # type: ignore[return-value]

    def find(self, class_id: int) -> FitnessClass | None:
        return self._repo.find(class_id)    # type: ignore[return-value]

    # ------------------------------------------------------------------ #
    # Commands                                                             #
    # ------------------------------------------------------------------ #

    def create_class(self, name: str, difficulty: str, capacity: int) -> FitnessClass:
        """Create, store, and return a new FitnessClass."""
        class_id = self._repo.next_id()
        fitness_class = FitnessClass(class_id, name, difficulty, capacity)
        self._repo.add(fitness_class)
        print(f"Fitness class created with id {class_id}")
        return fitness_class

    def enroll_member(self, member_id: int, class_id: int) -> None:
        """
        Enroll a member in a class and apply the polymorphic fee.

        Calls member.calculate_class_fee() — the correct discount is applied
        automatically based on the member's concrete subclass (POLYMORPHISM).
        """
        member = self._member_manager.find(member_id)
        if member is None:
            print("Member not found.")
            return

        fitness_class = self.find(class_id)
        if fitness_class is None:
            print("Class not found.")
            return

        if fitness_class.enroll(member):
            fee = member.calculate_class_fee()      # POLYMORPHISM in action
            member.charge(fee)
            print(f"Enrolled {member.name} in {fitness_class.name}.")
            print(
                f"Charged ${fee:.2f} for class "
                f"(base ${Member.BASE_CLASS_FEE:.2f}, "
                f"type: {member.membership_type})."
            )

    # ------------------------------------------------------------------ #
    # Display                                                              #
    # ------------------------------------------------------------------ #

    def list_classes(self, verbose: bool = True) -> None:
        print("\n=== Fitness Classes ===")
        if self._repo.is_empty():
            print("No classes found.")
        for c in self.all_classes():
            c.display_info(verbose)
        print()

    def show_roster(self, class_id: int) -> None:
        fitness_class = self.find(class_id)
        if fitness_class is None:
            print("Class not found.")
            return

        print(f"\nRoster for {fitness_class.name}:")
        if not fitness_class.roster:
            print("No members enrolled.")
            return

        for mid in fitness_class.roster:
            member = self._member_manager.find(mid)
            if member:
                print(f"- {member.name} ({member.membership_type})")


class TrainerManager:
    """Encapsulates all trainer-related business operations."""

    def __init__(self) -> None:
        self._repo = Repository()

    # ------------------------------------------------------------------ #
    # Read-only access                                                     #
    # ------------------------------------------------------------------ #

    def all_trainers(self) -> list[Trainer]:
        return self._repo.all()             # type: ignore[return-value]

    def find(self, trainer_id: int) -> Trainer | None:
        return self._repo.find(trainer_id)  # type: ignore[return-value]

    # ------------------------------------------------------------------ #
    # Commands                                                             #
    # ------------------------------------------------------------------ #

    def add_trainer(self, name: str, specialty: str, schedule: list[str]) -> Trainer:
        trainer_id = self._repo.next_id()
        trainer = Trainer(trainer_id, name, specialty)
        trainer.add_to_schedule(schedule)
        self._repo.add(trainer)
        print(f"Trainer added with id {trainer_id}")
        return trainer

    def replace_schedule(self, trainer_id: int, new_slots: list[str]) -> None:
        trainer = self.find(trainer_id)
        if trainer is None:
            print("Trainer not found.")
            return
        trainer.replace_schedule(new_slots)
        self._print_schedule(trainer)

    def extend_schedule(self, trainer_id: int, new_slots: list[str]) -> None:
        trainer = self.find(trainer_id)
        if trainer is None:
            print("Trainer not found.")
            return
        trainer.add_to_schedule(new_slots)
        self._print_schedule(trainer)

    # ------------------------------------------------------------------ #
    # Display                                                              #
    # ------------------------------------------------------------------ #

    def list_trainers(self, verbose: bool = True) -> None:
        print("\n=== Trainers ===")
        if self._repo.is_empty():
            print("No trainers found.")
        for t in self.all_trainers():
            t.display_info(verbose)
        print()

    def _print_schedule(self, trainer: Trainer) -> None:
        """Print the current schedule for a trainer."""
        print("Updated schedule:")
        for s in trainer.schedule:
            print(f"- {s}")


class ReportGenerator:
    """
    Produces summary reports by reading data from the three manager objects.

    ABSTRACTION: the menu layer only calls generate_summary(); all
    aggregation logic is hidden inside this class.
    """

    def __init__(
        self,
        member_manager: MemberManager,
        class_manager: ClassManager,
        trainer_manager: TrainerManager,
    ) -> None:
        self._members = member_manager
        self._classes = class_manager
        self._trainers = trainer_manager

    def generate_summary(self) -> None:
        """Print a full summary report to stdout."""
        print("\n=== Summary Report ===")
        print(f"Total members:             {len(self._members.all_members())}")
        print(f"Active members:            {self._members.active_count()}")
        print(f"Total outstanding balance: ${self._members.total_balance():.2f}")

        print("\nClasses:")
        for c in self._classes.all_classes():
            print(f"  - {c.name} ({c.difficulty}): {c.enrolled_count}/{c.capacity} enrolled")

        print("\nTrainers:")
        for t in self._trainers.all_trainers():
            print(f"  - {t.name} ({t.specialty})")

        print()