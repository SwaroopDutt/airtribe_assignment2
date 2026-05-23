# EventHub — Django REST API

A backend REST API for a simplified event ticketing platform.

## Setup

```bash
# Step 1: Create & activate virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Step 2: Install dependencies
pip install -r requirements.txt

# Step 3: Run migrations
python manage.py makemigrations
python manage.py migrate

# Step 4: (Optional) Seed sample data
python seed_data.py

# Step 5: Run server
python manage.py runserver
```

## Project Structure

```
eventhub/
├── eventhub/
│   ├── settings.py       # Django settings (DRF, middleware registered)
│   └── urls.py           # Root URL config
├── events/
│   ├── models.py         # Event & Reservation models
│   ├── serializers.py    # DRF serializers with validation
│   ├── views.py          # ListCreate + RetrieveUpdateDestroy + Cancel
│   ├── urls.py           # App URL patterns
│   └── middleware.py     # RequestLoggingMiddleware
├── seed_data.py          # Sample data loader
├── test_api.py           # 13-test API test suite
└── requirements.txt
```

## Endpoints

### Events

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/events/` | List all events |
| POST | `/api/events/` | Create event |
| GET | `/api/events/{id}/` | Get single event |
| PUT | `/api/events/{id}/` | Update event |
| DELETE | `/api/events/{id}/` | Delete event |
| GET | `/api/events/?status=upcoming` | Filter by status |
| GET | `/api/events/?venue=mumbai` | Filter by venue |

### Reservations

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/reservations/` | List all reservations |
| POST | `/api/reservations/` | Create reservation |
| GET | `/api/reservations/{id}/` | Get single reservation |
| GET | `/api/reservations/?event_id={id}` | Filter by event |
| POST | `/api/reservations/{id}/cancel/` | Cancel reservation |

## Sample API Requests

**Create Event — POST /api/events/**
```json
{
  "title": "PyCon India 2025",
  "name": "PyCon India 2025",
  "date": "2025-09-20",
  "venue": "NIMHANS Convention Centre, Bengaluru",
  "available_seats": 500,
  "status": "upcoming"
}
```

**Reserve Seats — POST /api/reservations/**
```json
{
  "event": 1,
  "attendee_name": "Priya Sharma",
  "attendee_email": "priya@example.com",
  "seats_reserved": 2
}
```
→ 201 Created, seats automatically deducted from event.

**Cancel — POST /api/reservations/{id}/cancel/**
→ 200 OK, status set to "cancelled", seats restored to event.

**Overbooking — seats_reserved > available_seats**
→ 400 Bad Request: `"Only X seat(s) available."`

**Completed event reservation**
→ 400 Bad Request: `"Cannot reserve seats for a completed event."`

## Middleware

`RequestLoggingMiddleware` logs every request:
```
[GET] /api/events/ - 200 (0.012s)
[POST] /api/reservations/ - 201 (0.045s)
```
