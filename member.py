"""
Defines the Member hierarchy and a factory function for creating members.

Classes:
    Member          - abstract base for all members (balance, active status)
    StudentMember   - 50% discount on class fees
    FacultyMember   - 75% discount on class fees
    CommunityMember - full class fee, no discount

Functions:
    create_member() - factory that returns the correct subclass instance
"""

from abc import abstractmethod
from base import Person


class Member(Person):
    """
    Abstract base class for all fitness-center members.

    Concrete subclasses (StudentMember, FacultyMember, CommunityMember) each
    override calculate_class_fee() to apply the correct discount — this is the
    primary site of POLYMORPHISM in the design.

    ENCAPSULATION: _active and _balance are private; callers use properties and
    explicit mutator methods (charge / record_payment) rather than direct
    dictionary access as in the original procedural code.
    """

    BASE_CLASS_FEE: float = 10.0    # single place to update the base price

    def __init__(self, member_id: int, name: str) -> None:
        super().__init__(member_id, name)
        self._active: bool = True
        self._balance: float = 0.0


    @property
    def active(self) -> bool:
        return self._active

    @property
    def balance(self) -> float:
        return self._balance

    @property
    @abstractmethod
    def membership_type(self) -> str:
        """Return the membership-type label (e.g. 'student')."""
        ...

    # ------------------------------------------------------------------ #
    # Mutators                                                             #
    # ------------------------------------------------------------------ #

    def deactivate(self) -> None:
        """Mark this member as inactive."""
        self._active = False

    def charge(self, amount: float) -> None:
        """Add a positive charge to the member's outstanding balance."""
        self._balance += amount

    def record_payment(self, amount: float) -> None:
        """Reduce the member's balance by the payment amount."""
        self._balance -= amount

    # ------------------------------------------------------------------ #
    # Polymorphic fee calculation                                          #
    # ------------------------------------------------------------------ #

    @abstractmethod
    def calculate_class_fee(self) -> float:
        """
        Return the discounted class fee for this membership type.

        POLYMORPHISM: each concrete subclass implements its own discount logic.
        The enroll logic calls this method without knowing the actual subclass.
        """
        ...

    # ------------------------------------------------------------------ #
    # Display                                                              #
    # ------------------------------------------------------------------ #

    def display_info(self, verbose: bool = True) -> None:
        """Print member info; verbose mode includes status and balance."""
        if verbose:
            status = "Active" if self._active else "Inactive"
            print(
                f"[{self._id}] {self._name} ({self.membership_type}, {status}) "
                f"Balance: ${self._balance:.2f}"
            )
        else:
            print(f"[{self._id}] {self._name}")


# ======================================================================= #
# Concrete member types                                                     #
# ======================================================================= #

class StudentMember(Member):
    """
    Member with a student discount (50% of base fee).

    POLYMORPHISM: overrides calculate_class_fee() with student-specific rate.
    """

    DISCOUNT_RATE: float = 0.50

    @property
    def membership_type(self) -> str:
        return "student"

    def calculate_class_fee(self) -> float:
        return self.BASE_CLASS_FEE * self.DISCOUNT_RATE


class FacultyMember(Member):
    """
    Member with a faculty discount (75% of base fee).

    POLYMORPHISM: overrides calculate_class_fee() with faculty-specific rate.
    """

    DISCOUNT_RATE: float = 0.75

    @property
    def membership_type(self) -> str:
        return "faculty"

    def calculate_class_fee(self) -> float:
        return self.BASE_CLASS_FEE * self.DISCOUNT_RATE


class CommunityMember(Member):
    """
    Community member — pays the full base fee (no discount).

    POLYMORPHISM: overrides calculate_class_fee() with the full rate.
    """

    @property
    def membership_type(self) -> str:
        return "community"

    def calculate_class_fee(self) -> float:
        return self.BASE_CLASS_FEE


# ======================================================================= #
# Factory                                                                   #
# ======================================================================= #

def create_member(member_id: int, name: str, membership_type: str) -> Member:
    """
    Factory that constructs the correct Member subclass based on membership_type.

    Keeps construction logic in one place so callers never need an if/elif
    chain to decide which class to instantiate. Unknown types default to
    CommunityMember.
    """
    factories = {
        "student": StudentMember,
        "faculty": FacultyMember,
        "community": CommunityMember,
    }
    cls = factories.get(membership_type, CommunityMember)
    return cls(member_id, name)