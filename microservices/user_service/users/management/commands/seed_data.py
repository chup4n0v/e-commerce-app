"""
Seed command – user_service
Creates 1 admin + 100 regular users.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import connection


User = get_user_model()

FIRST_NAMES = ["James","Mary","John","Patricia","Robert","Jennifer","Michael","Linda",
               "William","Barbara","David","Susan","Richard","Jessica","Joseph","Sarah",
               "Thomas","Karen","Charles","Lisa","Christopher","Nancy","Daniel","Betty",
               "Matthew","Margaret","Anthony","Sandra","Mark","Ashley","Donald","Kimberly",
               "Steven","Emily","Paul","Donna","Andrew","Michelle","Kenneth","Carol",
               "Joshua","Amanda","Kevin","Melissa","Brian","Deborah","George","Stephanie",
               "Timothy","Rebecca","Ronald","Sharon","Edward","Laura","Jason","Cynthia",
               "Jeffrey","Kathleen","Ryan","Amy","Jacob","Angela","Gary","Shirley",
               "Nicholas","Anna","Eric","Brenda","Jonathan","Pamela","Stephen","Emma",
               "Larry","Nicole","Justin","Helen","Scott","Samantha","Brandon","Katherine",
               "Benjamin","Christine","Samuel","Debra","Raymond","Rachel","Gregory","Carolyn",
               "Frank","Janet","Alexander","Catherine","Patrick","Maria","Jack","Heather"]

LAST_NAMES = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis",
              "Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson",
              "Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson","White",
              "Harris","Sanchez","Clark","Ramirez","Lewis","Robinson","Walker","Young",
              "Allen","King","Wright","Scott","Torres","Nguyen","Hill","Flores","Green",
              "Adams","Nelson","Baker","Hall","Rivera","Campbell","Mitchell","Carter","Roberts",
              "Phillips","Evans","Turner","Torres","Parker","Collins","Edwards","Stewart",
              "Flores","Morris","Nguyen","Murphy","Rivera","Cook","Rogers","Morgan","Peterson",
              "Cooper","Reed","Bailey","Bell","Gomez","Kelly","Howard","Ward","Cox","Diaz",
              "Richardson","Wood","Watson","Brooks","Bennett","Gray","James","Reyes","Cruz",
              "Hughes","Price","Myers","Long","Foster","Sanders","Ross","Morales","Powell",
              "Sullivan","Russell","Ortiz","Jenkins","Gutierrez","Perry","Butler","Barnes"]

ADDRESSES = [
    "123 Main St, New York, NY",        "456 Oak Ave, Los Angeles, CA",
    "789 Pine Rd, Chicago, IL",          "321 Elm St, Houston, TX",
    "654 Maple Dr, Phoenix, AZ",         "987 Cedar Ln, Philadelphia, PA",
    "147 Birch Blvd, San Antonio, TX",   "258 Walnut St, San Diego, CA",
    "369 Spruce Ave, Dallas, TX",        "741 Ash Ct, San Jose, CA",
    "852 Willow Way, Austin, TX",        "963 Poplar Pl, Jacksonville, FL",
    "159 Sycamore St, Fort Worth, TX",   "357 Magnolia Dr, Columbus, OH",
    "486 Chestnut Ave, Charlotte, NC",   "624 Hickory Ln, Indianapolis, IN",
    "735 Mulberry Blvd, San Francisco, CA","846 Juniper Rd, Seattle, WA",
    "957 Cypress Ct, Denver, CO",        "213 Redwood Way, Nashville, TN",
]


class Command(BaseCommand):
    help = "Seed user_service: 100 regular users (ids 1-100)"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Truncate users table first")

    def handle(self, *args, **options):
        if options["clear"]:
            with connection.cursor() as cur:
                cur.execute('TRUNCATE TABLE "users" RESTART IDENTITY CASCADE')
            self.stdout.write(self.style.WARNING("Users cleared."))

        # 100 regular users (ids 1-100)
        for i in range(1, 101):
            email    = f"user{i:03d}@example.com"
            username = f"user{i:03d}"
            fn   = FIRST_NAMES[(i - 1) % len(FIRST_NAMES)]
            ln   = LAST_NAMES[(i - 1) % len(LAST_NAMES)]
            addr = ADDRESSES[(i - 1) % len(ADDRESSES)]
            user, new = User.objects.get_or_create(
                email=email,
                defaults={"username": username, "first_name": fn, "last_name": ln,
                          "is_staff": False, "is_superuser": False,
                          "phone": f"+1-555-{i:04d}", "address": addr},
            )
            if new:
                user.set_password("Test1234!")
                user.save()
            self.stdout.write(f"  {'+'if new else'~'} [{user.id}] {email}")

        self.stdout.write(self.style.SUCCESS(f"\nDone. {User.objects.count()} users in DB. IDs 1-100."))
        self.stdout.write("Locust credentials:  user001@example.com … user100@example.com  |  pw: Test1234!")
