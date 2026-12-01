# HouseConnect

A simple rental-finding platform built with Django, MySQL, and Docker. At sign-up, users choose a separate **renter** or **house owner** account. Renters search registered houses and see the selected house's details; owners register and manage their own houses, rooms, photos, and prices.

## What it does

- Search available houses by location and room type.
- View a house number, costs for water/electricity/other contributions, distance from the road, exterior and room photos, owner contact, and its Google Maps location.
- Add up to three exterior photos per house and three photos per room.
- Hold an available room. It disappears immediately from search and is locked for six hours. Only the owner can release the hold, making it visible again.
- Notify the owner in their dashboard. If an owner email is added in Django admin, an email is also sent.
- Light/dark appearance and English/Swahili interface toggle.
- Separate renter and owner dashboards and permissions.
- Required unique house numbers and Google Maps coordinates for new house listings.
- Owner-written house rules and per-booking rental contracts, generated as PDFs after the owner accepts a room request.
- Renter PDF download, signed-PDF upload, and owner review/confirmation.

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

1. Register and choose **House owner**, or sign in to an existing owner account.
2. Select **Register a house** from the owner dashboard. Enter the required unique house number and exact map coordinates.
3. Add rooms and photos, then create the house's contract terms, including the house rules and each party's responsibilities and restrictions.
4. When a renter requests a room, negotiate with them. Accept the request when terms are agreed, then issue the contract with the negotiated rent, deposit, move-in date, lease duration, and monthly due day.
5. The renter downloads and prints the PDF, signs it, and uploads the signed PDF. Review the upload from the dashboard and confirm receipt to complete the contract.

## Renter workflow

1. Search for a house and open its details.
2. Sign in or register as a **Renter** to request a room. After registration or sign-in, HouseConnect returns you to the selected house.
3. Review your room requests and selected-house details in **My account**. Once the owner issues a contract, download and print it, sign it, then upload the signed PDF (up to 10 MB).

## Map location

When registering a house, open Google Maps and find the exact property. Right-click the location on a computer or press and hold on a phone, then copy the two coordinates shown: enter the first as latitude and the second as longitude. Both are required. The house details page opens those coordinates directly in Google Maps; no API key is required.

Contracts use the house rules written by the owner and record the details negotiated for that booking. HouseConnect does not generate legal clauses or provide legal advice. The current app records rental listings, room requests, and contract status; it does not collect rent payments online.
