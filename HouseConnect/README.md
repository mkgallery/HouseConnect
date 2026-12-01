# HouseConnect

A simple rental-finding platform built with Django, MySQL, and Docker. Renters register with **full name, phone number, and password**; owners use the same account to list houses, rooms, photos, and prices.

## What it does

- Search available houses by location and room type.
- View a house number, costs for water/electricity/other contributions, distance from the road, exterior and room photos, owner contact, and an OpenStreetMap link.
- Add up to three exterior photos per house and three photos per room.
- Hold an available room. It disappears immediately from search and is locked for six hours. Only the owner can release the hold, making it visible again.
- Notify the owner in their dashboard. If an owner email is added in Django admin, an email is also sent.
- Light/dark appearance and English/Swahili interface toggle.

## Start with Docker (recommended)

1. Copy `.env.example` to `.env` and change the secrets.
2. Start the system:

   ```powershell
   docker compose up --build
   ```

   The first build downloads Python packages. If your connection is slow, run the same command again; the Dockerfile is configured to wait longer and retry downloads.

3. Open http://localhost:8000.
4. To create an administrator account:

   ```powershell
   docker compose exec web python manage.py createsuperuser
   ```

   Visit http://localhost:8000/admin/ to manage users, listings, rooms, and bookings.

If port 8000 is already in use, set `WEB_PORT=8001` in `.env`, restart with
`docker compose up --build`, and open http://localhost:8001 instead.

## Local Python setup

Use MySQL and set `MYSQL_HOST`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, and `MYSQL_PORT` as environment variables. Then install the packages, migrate, and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations rentals
python manage.py migrate
python manage.py runserver
```

## Owner workflow

1. Register or sign in.
2. Select **My account → List a house**.
3. Add an exterior photo, rooms, then room photos from the dashboard.
4. When a renter holds a room, call them from the shown phone number. Release the room in the dashboard if it becomes available again.

## Map location

When adding a house, use the latitude and longitude from a map app. The renter’s **Show on map** button opens its exact location in OpenStreetMap. No paid map key is required.
