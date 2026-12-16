# Travel Mind - Multi-Agent AI Travel Planner (BCG586)

Planner Agent + Tool-Use Agent + Constraint-Checker Agent that iterate until the itinerary meets the user's budget and preferences.

## Run
    pip install -r requirements.txt
    uvicorn main:app --reload
Open http://127.0.0.1:8000

## Optional (better tips)
Set `GROQ_API_KEY` or `GEMINI_API_KEY` (e.g. `set GROQ_API_KEY=...` on Windows). Without keys the system still works (rule-based planner).

## Files
- `agents.py` - the three agents + orchestration loop
- `data.py` - curated attractions, hotel and food rates (5 destinations, 7 origins)
- `main.py` - FastAPI server; `static/index.html` - web UI
- Live data: weather via Open-Meteo (no key). Fares are distance-based estimates.

## Extend
Add cities in `data.py`; add real flight/hotel APIs inside `tool_agent()`.

## v2 additions
- Any city worldwide as origin/destination (Open-Meteo geocoding, no key). Live attractions for non-curated cities need a free `OPENTRIPMAP_KEY`.
- Bus / Train / Flight comparison with estimated cost and duration; user can lock a preferred mode.
- Natural-language input (LLM if `GROQ_API_KEY`/`GEMINI_API_KEY` is set, else rule-based NLP).
- `python evaluate.py` runs 10 test trips and writes `evaluation_results.csv` for your report.

## v3: accounts, database, app shell
- Open http://127.0.0.1:8000 -> Login / Create account (passwords stored as salted PBKDF2 hashes, token sessions).
- App at /app: Home dashboard, Plan, My Trips (saved plans), Trip Wallet (real expenses vs planned, per category).
- Database: SQLite file `travelmind.db` is created automatically (tables: users, sessions, trips, expenses). Delete the file to reset.
- Photos: loaded live from Wikipedia / Wikimedia Commons.

## v4: Trip Hub
- Top navigation bar: Home | Plan trip | My Trips | Trip Hub | Wallet.
- Trip Hub: book a stay (rooms, deluxe option), order food (menu, cart, live order tracker), weather outlook with smart packing list, booking history. Payments are simulated (demo). Every booking/order is added to the Wallet automatically.
- Plan results: weather outlook strip and a what-if cost explorer (transport x stay matrix, tap a cell to re-plan).
- If you upgrade from an older version, keep or delete `travelmind.db`; the new `bookings` table is created automatically.

## v5: assistant, PDF, admin, sharing, map
- AI Trip Assistant (💬 button): uses Groq/Gemini if a key is set, otherwise answers from your trip data (food, weather, budget, a given day, how packed it is).
- PDF: "📄 PDF" on a plan or in Trip Hub > Share (use "Save as PDF" in the print window).
- Admin dashboard: the FIRST registered account is the admin (📊 Admin tab): users, trips, bookings, value, popular destinations, trips per day.
- Cancel bookings (Trip Hub > My bookings): refunds and removes it from the Wallet.
- Share link (read-only) + expense split ("Paid by" in the Wallet).
- Route map (Leaflet + OpenStreetMap, coordinates from Wikipedia): needs internet.

## v6: real-time + guide's changes
- Email check at sign-up: format, dummy/disposable blocklist, live MX lookup. To verify the real inbox, set SMTP env vars before starting the server
  (Gmail: enable 2-step verification, create an App Password), then a 6-digit code is emailed and must be entered:
    set SMTP_USER=youraddress@gmail.com
    set SMTP_PASS=your_16_char_app_password
  Without SMTP the format/dummy/MX checks still apply, but a real-looking address cannot be proven to be the user's.
- Start date can't be in the past (browser + server check); default is today's real date. Live clock, live weather and trip countdown/status on Home.
- Hotel booking now has editable Guests and Nights (shows nights / days and rooms).
- 13 curated destinations (added Delhi, Agra, Udaipur, Varanasi, Rishikesh, Ooty, Kochi, Darjeeling); any other city works with an OpenTripMap key.

## Email verification setup (required for sign-up)
1. Copy `.env.example` to `.env` and put your Gmail address and a Gmail App Password in it (no terminal commands needed).
2. Restart the server. Sign-up now emails a 6-digit code; the account is created only after the code is entered.
3. Remove a wrongly created account: `python manage.py delete-user someone@gmail.com` (list users with `python manage.py list`).
