import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eventhub.settings')
django.setup()

from events.models import Event, Reservation

# Clear existing
Reservation.objects.all().delete()
Event.objects.all().delete()

e1 = Event.objects.create(
    title="PyCon India 2025",
    name="PyCon India 2025",
    date="2025-09-20",
    venue="NIMHANS Convention Centre, Bengaluru",
    available_seats=500,
    status="upcoming"
)

e2 = Event.objects.create(
    title="Django Meetup Bengaluru",
    name="Django Meetup Bengaluru",
    date="2025-06-15",
    venue="HasGeek, Bengaluru",
    available_seats=80,
    status="upcoming"
)

e3 = Event.objects.create(
    title="AWS re:Invent India",
    name="AWS re:Invent India",
    date="2024-11-10",
    venue="Bombay Exhibition Centre, Mumbai",
    available_seats=0,
    status="completed"
)

r1 = Reservation.objects.create(
    event=e1,
    attendee_name="Priya Sharma",
    attendee_email="priya@example.com",
    seats_reserved=2,
    status="confirmed"
)
e1.available_seats -= 2
e1.save()

print("✅ Seed data created:")
print(f"   Events: {Event.objects.count()}")
print(f"   Reservations: {Reservation.objects.count()}")
