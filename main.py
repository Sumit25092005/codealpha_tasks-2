from __future__ import annotations

from hotel_system import HotelReservationSystem


def print_rooms(rooms) -> None:
    if not rooms:
        print("No rooms available for the selected criteria.")
        return

    print("\nAvailable Rooms")
    print("-" * 72)
    for room in rooms:
        print(
            f"{room.room_id} | Room {room.number} | {room.category:<8} | "
            f"Capacity: {room.capacity} | ${room.price_per_night:.2f}/night"
        )
        print(f"  {room.description}")


def print_booking_details(details: dict) -> None:
    reservation = details["reservation"]
    room = details["room"]
    payment = details["payment"]

    print("\nBooking Details")
    print("-" * 72)
    print(f"Reservation ID : {reservation['reservation_id']}")
    print(f"Guest          : {reservation['guest_name']} ({reservation['guest_email']})")
    print(f"Room           : {room['number']} - {room['category']} ({room['description']})")
    print(f"Stay           : {reservation['check_in']} to {reservation['check_out']}")
    print(f"Reservation    : {reservation['status']}")
    print(f"Payment        : {payment['status']} via {payment['method']}")
    print(f"Total Amount   : ${reservation['total_amount']:.2f}")


def menu() -> None:
    system = HotelReservationSystem()

    while True:
        print("\nHotel Reservation System")
        print("1. Search Rooms")
        print("2. Book Room")
        print("3. Cancel Reservation")
        print("4. View Booking Details")
        print("5. List Reservations")
        print("6. Exit")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                check_in = input("Check-in date (YYYY-MM-DD): ").strip()
                check_out = input("Check-out date (YYYY-MM-DD): ").strip()
                category = input("Room category (Standard/Deluxe/Suite or blank): ").strip() or None
                print_rooms(system.search_rooms(check_in, check_out, category))

            elif choice == "2":
                guest_name = input("Guest name: ").strip()
                guest_email = input("Guest email: ").strip()
                check_in = input("Check-in date (YYYY-MM-DD): ").strip()
                check_out = input("Check-out date (YYYY-MM-DD): ").strip()
                category = input("Preferred category (Standard/Deluxe/Suite): ").strip()
                available_rooms = system.search_rooms(check_in, check_out, category)
                print_rooms(available_rooms)
                if not available_rooms:
                    continue

                room_id = input("Enter the room ID to book: ").strip()
                payment_method = input("Payment method (Card/UPI/Cash): ").strip()
                reservation = system.book_room(
                    guest_name,
                    guest_email,
                    room_id,
                    check_in,
                    check_out,
                    payment_method,
                )
                print(f"Reservation confirmed. Your booking ID is {reservation.reservation_id}.")

            elif choice == "3":
                reservation_id = input("Reservation ID: ").strip()
                reservation = system.cancel_reservation(reservation_id)
                print(f"Reservation {reservation.reservation_id} cancelled successfully.")

            elif choice == "4":
                reservation_id = input("Reservation ID: ").strip()
                print_booking_details(system.get_booking_details(reservation_id))

            elif choice == "5":
                reservations = system.list_reservations()
                if not reservations:
                    print("No reservations found.")
                    continue

                print("\nReservations")
                print("-" * 72)
                for reservation in reservations:
                    print(
                        f"{reservation.reservation_id} | {reservation.guest_name:<20} | "
                        f"{reservation.check_in} to {reservation.check_out} | {reservation.status}"
                    )

            elif choice == "6":
                print("Goodbye.")
                break

            else:
                print("Invalid choice. Please choose a valid option.")

        except ValueError as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    menu()
