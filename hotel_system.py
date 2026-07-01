from __future__ import annotations

from dataclasses import asdict
from datetime import date
from pathlib import Path
from uuid import uuid4

from models import Payment, PaymentStatus, Reservation, ReservationStatus, Room, RoomCategory
from storage import JsonStorage


class HotelReservationSystem:
    def __init__(self, data_dir: str | Path = "data"):
        self.data_dir = Path(data_dir)
        self.room_storage = JsonStorage(self.data_dir / "rooms.json")
        self.reservation_storage = JsonStorage(self.data_dir / "reservations.json")
        self.payment_storage = JsonStorage(self.data_dir / "payments.json")
        self._seed_rooms()

    def _seed_rooms(self) -> None:
        if self.room_storage.read():
            return

        rooms = [
            Room("R001", "101", RoomCategory.STANDARD.value, 120.0, 2, "Cozy standard room with city view."),
            Room("R002", "102", RoomCategory.STANDARD.value, 135.0, 2, "Standard room with workspace."),
            Room("R003", "201", RoomCategory.DELUXE.value, 190.0, 3, "Spacious deluxe room with balcony."),
            Room("R004", "202", RoomCategory.DELUXE.value, 210.0, 3, "Deluxe room with lounge corner."),
            Room("R005", "301", RoomCategory.SUITE.value, 320.0, 4, "Executive suite with living area."),
            Room("R006", "302", RoomCategory.SUITE.value, 375.0, 5, "Premium suite with panoramic view."),
        ]
        self.room_storage.write([room.to_dict() for room in rooms])

    def _load_rooms(self) -> list[Room]:
        return [Room.from_dict(item) for item in self.room_storage.read()]

    def _load_reservations(self) -> list[Reservation]:
        return [Reservation.from_dict(item) for item in self.reservation_storage.read()]

    def _load_payments(self) -> list[Payment]:
        return [Payment.from_dict(item) for item in self.payment_storage.read()]

    def _save_reservations(self, reservations: list[Reservation]) -> None:
        self.reservation_storage.write([reservation.to_dict() for reservation in reservations])

    def _save_payments(self, payments: list[Payment]) -> None:
        self.payment_storage.write([payment.to_dict() for payment in payments])

    def search_rooms(self, check_in: str, check_out: str, category: str | None = None) -> list[Room]:
        check_in_date, check_out_date = self._parse_dates(check_in, check_out)
        rooms = self._load_rooms()
        reservations = self._load_reservations()

        available_rooms = []
        for room in rooms:
            if category and room.category.lower() != category.lower():
                continue

            conflict = any(
                reservation.room_id == room.room_id
                and reservation.status == ReservationStatus.CONFIRMED.value
                and reservation.overlaps(check_in_date, check_out_date)
                for reservation in reservations
            )
            if not conflict:
                available_rooms.append(room)

        return available_rooms

    def book_room(
        self,
        guest_name: str,
        guest_email: str,
        room_id: str,
        check_in: str,
        check_out: str,
        payment_method: str,
    ) -> Reservation:
        check_in_date, check_out_date = self._parse_dates(check_in, check_out)
        rooms = self._load_rooms()
        room = next((item for item in rooms if item.room_id == room_id), None)
        if room is None:
            raise ValueError("Room not found.")

        if room_id not in {item.room_id for item in self.search_rooms(check_in, check_out, room.category)}:
            raise ValueError("Room is not available for the selected dates.")

        total_amount = (check_out_date - check_in_date).days * room.price_per_night
        reservation_id = f"RES-{uuid4().hex[:8].upper()}"
        payment_id = f"PAY-{uuid4().hex[:8].upper()}"

        payment = Payment(
            payment_id=payment_id,
            reservation_id=reservation_id,
            amount=total_amount,
            method=payment_method,
            status=PaymentStatus.COMPLETED.value,
        )
        reservation = Reservation(
            reservation_id=reservation_id,
            guest_name=guest_name,
            guest_email=guest_email,
            room_id=room_id,
            check_in=check_in_date.isoformat(),
            check_out=check_out_date.isoformat(),
            total_amount=total_amount,
            status=ReservationStatus.CONFIRMED.value,
            payment_id=payment_id,
        )

        reservations = self._load_reservations()
        payments = self._load_payments()
        reservations.append(reservation)
        payments.append(payment)
        self._save_reservations(reservations)
        self._save_payments(payments)
        return reservation

    def cancel_reservation(self, reservation_id: str) -> Reservation:
        reservations = self._load_reservations()
        reservation = next((item for item in reservations if item.reservation_id == reservation_id), None)
        if reservation is None:
            raise ValueError("Reservation not found.")
        if reservation.status == ReservationStatus.CANCELLED.value:
            raise ValueError("Reservation is already cancelled.")

        reservation.status = ReservationStatus.CANCELLED.value
        self._save_reservations(reservations)

        payments = self._load_payments()
        payment = next((item for item in payments if item.payment_id == reservation.payment_id), None)
        if payment:
            payment.status = PaymentStatus.REFUNDED.value
            self._save_payments(payments)

        return reservation

    def get_booking_details(self, reservation_id: str) -> dict:
        reservation = next(
            (item for item in self._load_reservations() if item.reservation_id == reservation_id),
            None,
        )
        if reservation is None:
            raise ValueError("Reservation not found.")

        room = next(item for item in self._load_rooms() if item.room_id == reservation.room_id)
        payment = next(item for item in self._load_payments() if item.payment_id == reservation.payment_id)

        return {
            "reservation": reservation.to_dict(),
            "room": room.to_dict(),
            "payment": payment.to_dict(),
        }

    def list_reservations(self) -> list[Reservation]:
        return self._load_reservations()

    @staticmethod
    def _parse_dates(check_in: str, check_out: str) -> tuple[date, date]:
        try:
            check_in_date = date.fromisoformat(check_in)
            check_out_date = date.fromisoformat(check_out)
        except ValueError as error:
            raise ValueError("Dates must use YYYY-MM-DD format.") from error

        if check_in_date >= check_out_date:
            raise ValueError("Check-out date must be after check-in date.")

        if check_in_date < date.today():
            raise ValueError("Check-in date cannot be in the past.")

        return check_in_date, check_out_date
