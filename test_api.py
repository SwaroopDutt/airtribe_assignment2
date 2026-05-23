import os, django, json
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eventhub.settings')
django.setup()

from django.test import TestCase, Client
from events.models import Event, Reservation

client = Client()
results = []

def test(name, response, expected_status, check=None):
    passed = response.status_code == expected_status
    if check and passed:
        data = response.json()
        passed = check(data)
    status_icon = "✅" if passed else "❌"
    results.append((status_icon, name, response.status_code))
    print(f"{status_icon} {name} → {response.status_code}")
    if not passed:
        try:
            print(f"   Body: {response.json()}")
        except:
            pass

# 1. List all events
r = client.get('/api/events/')
test("GET /api/events/ — list all", r, 200, lambda d: len(d) >= 1)

# 2. Create event
payload = {
    "title": "Test Conf",
    "name": "Test Conf",
    "date": "2025-12-01",
    "venue": "Mumbai",
    "available_seats": 100,
    "status": "upcoming"
}
r = client.post('/api/events/', data=json.dumps(payload), content_type='application/json')
test("POST /api/events/ — create", r, 201)
event_id = r.json()['id'] if r.status_code == 201 else None

# 3. Get single event
if event_id:
    r = client.get(f'/api/events/{event_id}/')
    test(f"GET /api/events/{event_id}/ — detail", r, 200)

# 4. Update event (PUT)
if event_id:
    updated = {**payload, "available_seats": 90}
    r = client.put(f'/api/events/{event_id}/', data=json.dumps(updated), content_type='application/json')
    test(f"PUT /api/events/{event_id}/ — update", r, 200)

# 5. Filter by status
r = client.get('/api/events/?status=upcoming')
test("GET /api/events/?status=upcoming", r, 200)

# 6. Filter by venue
r = client.get('/api/events/?venue=Mumbai')
test("GET /api/events/?venue=Mumbai", r, 200)

# 7. Create reservation
if event_id:
    res_payload = {
        "event": event_id,
        "attendee_name": "Swaroop Dutt",
        "attendee_email": "swaroop@example.com",
        "seats_reserved": 2
    }
    r = client.post('/api/reservations/', data=json.dumps(res_payload), content_type='application/json')
    test("POST /api/reservations/ — create", r, 201)
    res_id = r.json()['id'] if r.status_code == 201 else None

    # Verify seat deduction
    r2 = client.get(f'/api/events/{event_id}/')
    seats = r2.json()['available_seats']
    print(f"   ↳ Seats after reservation: {seats} (expected 88)")

    # 8. Get single reservation
    if res_id:
        r = client.get(f'/api/reservations/{res_id}/')
        test(f"GET /api/reservations/{res_id}/ — detail", r, 200)

    # 9. List reservations filtered by event
    r = client.get(f'/api/reservations/?event_id={event_id}')
    test("GET /api/reservations/?event_id=... — filter by event", r, 200)

    # 10. Cancel reservation
    if res_id:
        r = client.post(f'/api/reservations/{res_id}/cancel/')
        test(f"POST /api/reservations/{res_id}/cancel/ — cancel", r, 200,
             lambda d: d['status'] == 'cancelled')

        # Verify seats restored
        r2 = client.get(f'/api/events/{event_id}/')
        seats = r2.json()['available_seats']
        print(f"   ↳ Seats after cancel: {seats} (expected 90)")

# 11. Overbooking guard
if event_id:
    bad_payload = {
        "event": event_id,
        "attendee_name": "Test User",
        "attendee_email": "t@t.com",
        "seats_reserved": 9999
    }
    r = client.post('/api/reservations/', data=json.dumps(bad_payload), content_type='application/json')
    test("POST /api/reservations/ — overbooking blocked (400)", r, 400)

# 12. Reserve on completed event
completed = Event.objects.filter(status='completed').first()
if completed:
    bad = {
        "event": completed.id,
        "attendee_name": "X",
        "attendee_email": "x@x.com",
        "seats_reserved": 1
    }
    r = client.post('/api/reservations/', data=json.dumps(bad), content_type='application/json')
    test("POST /api/reservations/ — completed event blocked (400)", r, 400)

# 13. Delete event
if event_id:
    r = client.delete(f'/api/events/{event_id}/')
    test(f"DELETE /api/events/{event_id}/ — delete", r, 204)

print(f"\n{'─'*50}")
passed = sum(1 for r in results if r[0] == '✅')
print(f"Tests passed: {passed}/{len(results)}")
