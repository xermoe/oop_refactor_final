"""
User interface layer. Each menu class handles input/output for one
subsystem and delegates all business logic to its corresponding manager.

Classes:
    MemberMenu  - member sub-menu
    ClassMenu   - fitness-class sub-menu
    TrainerMenu - trainer sub-menu
    MainMenu    - top-level controller; composes all managers and menus
"""

import sys

from utils import read_int, read_nonempty, pause
from managers import MemberManager, ClassManager, TrainerManager, ReportGenerator
from fitness_class import FitnessClass


class MemberMenu:
    """Interactive sub-menu for member operations."""

    def __init__(self, manager: MemberManager) -> None:
        self._manager = manager

    def run(self) -> None:
        while True:
            print("\n=== Member Menu ===")
            print("1. Add member")
            print("2. List members")
            print("3. Deactivate member")
            print("4. Add charge to member")
            print("5. Record payment from member")
            print("6. Back to main menu")
            choice = read_int("Choice: ", min_value=1, max_value=6)

            if choice == 1:
                self._add_member()
            elif choice == 2:
                self._manager.list_members()
            elif choice == 3:
                self._deactivate()
            elif choice == 4:
                self._add_charge()
            elif choice == 5:
                self._record_payment()
            elif choice == 6:
                break

            pause()

    # ------------------------------------------------------------------ #
    # Private input helpers                                                #
    # ------------------------------------------------------------------ #

    def _add_member(self) -> None:
        print("\n=== Add New Member ===")
        name = read_nonempty("Name: ")
        print("Membership types: student, faculty, community")
        membership_type = input("Membership type: ").strip().lower()
        if membership_type not in ("student", "faculty", "community"):
            print("Unknown type. Defaulting to 'community'.")
            membership_type = "community"
        self._manager.add_member(name, membership_type)

    def _deactivate(self) -> None:
        print("\n=== Deactivate Member ===")
        self._manager.list_members(verbose=False)
        mid = read_int("Enter member id to deactivate: ")
        self._manager.deactivate(mid)

    def _add_charge(self) -> None:
        print("\n=== Add Charge to Member ===")
        self._manager.list_members(verbose=False)
        mid = read_int("Enter member id to charge: ")
        try:
            amount = float(input("Charge amount: $"))
        except ValueError:
            print("Invalid amount.")
            return
        self._manager.add_charge(mid, amount)

    def _record_payment(self) -> None:
        print("\n=== Record Payment ===")
        self._manager.list_members(verbose=False)
        mid = read_int("Enter member id: ")
        try:
            amount = float(input("Payment amount: $"))
        except ValueError:
            print("Invalid amount.")
            return
        self._manager.record_payment(mid, amount)


class ClassMenu:
    """Interactive sub-menu for fitness-class operations."""

    def __init__(self, class_manager: ClassManager, member_manager: MemberManager) -> None:
        self._class_manager = class_manager
        self._member_manager = member_manager

    def run(self) -> None:
        while True:
            print("\n=== Classes Menu ===")
            print("1. Create fitness class")
            print("2. List fitness classes")
            print("3. Enroll member in class")
            print("4. Show class roster")
            print("5. Back to main menu")
            choice = read_int("Choice: ", min_value=1, max_value=5)

            if choice == 1:
                self._create_class()
            elif choice == 2:
                self._class_manager.list_classes()
            elif choice == 3:
                self._enroll()
            elif choice == 4:
                self._show_roster()
            elif choice == 5:
                break

            pause()

    # ------------------------------------------------------------------ #
    # Private input helpers                                                #
    # ------------------------------------------------------------------ #

    def _create_class(self) -> None:
        print("\n=== Create Fitness Class ===")
        name = read_nonempty("Class name: ")
        difficulty = input("Difficulty (beginner/intermediate/advanced): ").strip().lower()
        if difficulty not in FitnessClass.VALID_DIFFICULTIES:
            print("Unknown difficulty. Defaulting to 'beginner'.")
            difficulty = "beginner"
        capacity = read_int("Capacity: ", min_value=1)
        self._class_manager.create_class(name, difficulty, capacity)

    def _enroll(self) -> None:
        print("\n=== Enroll Member in Class ===")
        self._member_manager.list_members(verbose=False)
        mid = read_int("Enter member id: ")
        self._class_manager.list_classes(verbose=False)
        cid = read_int("Enter class id: ")
        self._class_manager.enroll_member(mid, cid)

    def _show_roster(self) -> None:
        print("\n=== Class Roster ===")
        self._class_manager.list_classes(verbose=False)
        cid = read_int("Enter class id: ")
        self._class_manager.show_roster(cid)


class TrainerMenu:
    """Interactive sub-menu for trainer operations."""

    def __init__(self, manager: TrainerManager) -> None:
        self._manager = manager

    def run(self) -> None:
        while True:
            print("\n=== Trainer Menu ===")
            print("1. Add trainer")
            print("2. List trainers")
            print("3. Update trainer schedule")
            print("4. Back to main menu")
            choice = read_int("Choice: ", min_value=1, max_value=4)

            if choice == 1:
                self._add_trainer()
            elif choice == 2:
                self._manager.list_trainers()
            elif choice == 3:
                self._update_schedule()
            elif choice == 4:
                break

            pause()

    # ------------------------------------------------------------------ #
    # Private input helpers                                                #
    # ------------------------------------------------------------------ #

    def _add_trainer(self) -> None:
        print("\n=== Add Trainer ===")
        name = read_nonempty("Trainer name: ")
        specialty = read_nonempty("Specialty (e.g., yoga, strength, cardio): ")
        schedule: list[str] = []
        print("Enter trainer availability (e.g., Mon 9-11). Leave blank to stop.")
        while True:
            slot = input("Availability: ").strip()
            if not slot:
                break
            schedule.append(slot)
        self._manager.add_trainer(name, specialty, schedule)

    def _update_schedule(self) -> None:
        print("\n=== Update Trainer Schedule ===")
        self._manager.list_trainers(verbose=False)
        tid = read_int("Enter trainer id: ")
        trainer = self._manager.find(tid)
        if trainer is None:
            print("Trainer not found.")
            return

        print("Current schedule:")
        for s in trainer.schedule:
            print(f"- {s}")

        print("1. Replace schedule")
        print("2. Add to schedule")
        choice = read_int("Choice: ", min_value=1, max_value=2)

        new_slots: list[str] = []
        label = "Enter new" if choice == 1 else "Enter additional"
        print(f"{label} availability (blank to finish):")
        while True:
            slot = input("Availability: ").strip()
            if not slot:
                break
            new_slots.append(slot)

        if choice == 1:
            self._manager.replace_schedule(tid, new_slots)
        else:
            self._manager.extend_schedule(tid, new_slots)


class MainMenu:
    """
    Top-level application controller.

    Constructs all managers and sub-menus, then owns the main event loop.
    This is the only class that knows about every subsystem.
    """

    def __init__(self) -> None:
        # Business logic layer
        self._member_manager  = MemberManager()
        self._class_manager   = ClassManager(self._member_manager)
        self._trainer_manager = TrainerManager()
        self._reporter        = ReportGenerator(
            self._member_manager,
            self._class_manager,
            self._trainer_manager,
        )

        # UI layer
        self._member_menu  = MemberMenu(self._member_manager)
        self._class_menu   = ClassMenu(self._class_manager, self._member_manager)
        self._trainer_menu = TrainerMenu(self._trainer_manager)

    def run(self) -> None:
        while True:
            print("\n=== Campus Fitness Center Management ===")
            print("1. Manage members")
            print("2. Manage classes")
            print("3. Manage trainers")
            print("4. Show summary report")
            print("5. Exit")
            choice = read_int("Choice: ", min_value=1, max_value=5)

            if choice == 1:
                self._member_menu.run()
            elif choice == 2:
                self._class_menu.run()
            elif choice == 3:
                self._trainer_menu.run()
            elif choice == 4:
                self._reporter.generate_summary()
                pause()
            elif choice == 5:
                print("Goodbye!")
                sys.exit(0)