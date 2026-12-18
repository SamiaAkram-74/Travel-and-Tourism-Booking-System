# ExploreVista Balanced — Travel & Tourism Booking System

A polished but moderate-complexity semester project specifically organized for **five students, five functional modules, and five SQLite tables**. It uses HTML, CSS, vanilla JavaScript, Python Flask and SQLite. The professional scenic homepage and local photo assets are retained from the Premium edition. No complicated extra services are included.

## Run in VS Code
1. Extract the ZIP and open `ExploreVista_Balanced` (the folder with app.py) in VS Code.
2. With Python 3.10 or later installed, open Terminal → New Terminal.
3. Run:

```powershell
python -m pip install -r requirements.txt
python app.py
```

4. Open **http://127.0.0.1:5000/**. Keep the terminal running, and press Ctrl+C to stop. If you already have the Premium site running, stop it first or use another port.

Alternatively, on Windows double-click `run_windows.bat` (creates a local virtual environment); on macOS/Linux run `sh run_mac_linux.sh`. Initial dependency installation needs internet access. No Node.js, MySQL, MongoDB, XAMPP or external service is needed.

## Exactly five modules

| Student | Module | Python file | Table | What it does |
|---|---|---|---|---|
| 1 | User Accounts | modules/auth.py | users | Register, login, logout, edit profile/password, user/admin roles |
| 2 | Tour Destinations | modules/destinations.py | tours | Location/name search, budget and price filters, destination itinerary, admin update price |
| 3 | Hotel Reservation | modules/hotels.py | hotels | City/star/budget/price filters, hotel photos and amenities, Standard/Deluxe rates, admin price editing |
| 4 | Flight Reservation | modules/transportation.py | flights | From/To/airline search and price sort, flight times/durations, Economy/Business fares, admin rate editing |
| 5 | Booking Management | modules/bookings.py | bookings | Checkout, quantity and date validation, availability, live price/discount, booking history and cancellation, printable receipt, simple admin overview |

The shared application entry point, database connection, CSS and helper functions are infrastructure, not additional feature modules. Each student explains one module's Python routes, related templates and JavaScript, corresponding database table and user interaction.

## How to demo
- Customer: register a fictional account, then sign in.
- Admin: `admin@explorevista.local` / `VistaAdmin2026!`. The simple dashboard is at http://127.0.0.1:5000/bookings/admin. It displays booking counts, demo revenue, customer reservations and editable prices. It does not implement a separate sixth module.
- Browse a tour, filter hotels by budget/star, and search a flight by route.
- Select an option, arrival date(s), quantity and promo code TRAVEL10 (10%).
- Confirm, inspect booking reference/history, print or use the browser's Save as PDF, and cancel.
- Sign in to the admin account and change a catalogue rate. New bookings use the new rate; previous reservations retain the old saved price.

## How pricing and inventory work

- Tour: rate × travelers.
- Hotel: selected Standard or Deluxe nightly rate × room quantity × nights. Check-out date is exclusive.
- Flight: selected Economy or Business one-way fare × passengers.
- TRAVEL10 applies a 10% whole-PKR discount. Only this one simple promo code is included.
- The browser previews the cost; Python calculates it again before saving.
- Each tour/flight checks the selected departure date. A hotel checks each night. To keep the project understandable, both room categories share the hotel's total available capacity, and both cabin classes share the flight's total seats. There is no separate seat map, room allocation, or round-trip booking.
- Only confirmed bookings hold capacity. Cancellation updates the status and releases capacity. Dates, foreign keys, validation, password hashing, sessions, parameterized queries and CSRF checks are present.

## Database

Use DB Browser for SQLite to inspect `database/travel.db`. It contains five application tables with six tours, six hotels and six flight routes, one demo admin and no customer/bookings at delivery. (SQLite itself adds an internal sqlite_sequence table.)

The bookings table contains user_id, and one of tour_id, hotel_id or flight_id. It stores the chosen option, dates, quantity, unit price, subtotal, discount, total and status. A customer can only read their own bookings. The app uses a transaction when confirming to prevent overselling.

`python verify_database.py` checks integrity without editing the database. If this release's travel.db is deleted, app startup regenerates sample inventory from schema.sql. **Keep this release in its own folder: its simplified database is not compatible with the Premium edition.**

## Testing

`python -m unittest discover -s tests -v` runs isolated database tests. Refer to TEST_RESULTS.md for results. See TEAM_ROLES.md and LIVE_MODIFICATIONS.md for module explanations and viva practice.

## Academic boundaries

This is a functional local demonstration, not commercial travel booking. Inventory, flights, prices and photo-realistic images are illustrative; the original generated landscape/hotel photos are retained. No payments, live APIs, card details, real reservations, emails or messages are collected/sent. The development server and seeded demo account are not appropriate for production; change demo admin credentials if shared.
