from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from enum import Enum


DATE_FORMAT = "%Y-%m-%d"


class RoomCategory(str, Enum):
    STANDARD = "Standard"
    DELUXE = "Deluxe"
    SUITE = "Suite"


class ReservationStatus(str, Enum):
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"


class PaymentStatus(str, Enum):
    COMPLETED = "Completed"
    REFUNDED = "Refunded"


@dataclass
class Room:
    room_id: str
    number: str
    category: str
    price_per_night: float
    capacity: int
    description: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Room":
        return cls(**data)


@dataclass
class Payment:
    payment_id: str
    reservation_id: str
    amount: float
    method: str
    status: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Payment":
        return cls(**data)


@dataclass
class Reservation:
    reservation_id: str
    guest_name: str
    guest_email: str
    room_id: str
    check_in: str
    check_out: str
    total_amount: float
    status: str
    payment_id: str

    def overlaps(self, check_in: date, check_out: date) -> bool:
        current_check_in = date.fromisoformat(self.check_in)
        current_check_out = date.fromisoformat(self.check_out)
        return check_in < current_check_out and check_out > current_check_in

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Reservation":
        return cls(**data)
