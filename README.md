# Hotel Reservation System

A simple Java hotel reservation system that uses object-oriented design and file I/O to search rooms, create reservations, cancel bookings, simulate payments, and view booking details.

## Features

- Room categorization: Standard, Deluxe, and Suite
- Search available rooms by date and category
- Create and cancel reservations
- Simulated payment tracking with refund status on cancellation
- Booking details and reservation listing
- CSV-backed persistence for rooms, reservations, and payments

## Project Structure

- `src/Main.java` - console app entry point
- `src/HotelReservationSystem.java` - booking and availability logic
- `src/Room.java`, `src/Reservation.java`, `src/Payment.java` - domain models
- `src/FileStorage.java` - file persistence
- `data/` - generated at runtime for room, reservation, and payment records

## Compile And Run

```bash
javac src/*.java
java -cp src Main
```

## Notes

- Dates must be entered in `YYYY-MM-DD` format.
- Check-in must be today or later.
- Room inventory is seeded automatically on first run into the `data/` directory.
