import django, os
from decouple import config
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model
from faker import Faker
import random

DJANGO_SETTINGS_MODULE: str = config("DJANGO_SETTINGS_MODULE")
os.environ["DJANGO_SETTINGS_MODULE"] = DJANGO_SETTINGS_MODULE
django.setup()

User = get_user_model()
fake = Faker()
from accounts.models import User

# domains = ["gmail.com", "yahoo.com", "outlook.com", "icloud.com", "protonmail.com"]

# patients = []

# for i in range(250):
#     first = fake.first_name()
#     last = fake.last_name()

#     email_name = f"{first}.{last}".lower().replace(" ", "")
#     domain = random.choice(domains)

#     email = f"{email_name}{i}@{domain}"

#     patients.append(
#         User(
#             username=f"{first}{last}",
#             email=email,
#             first_name=first,
#             last_name=last,
#             role="Patient",
#             password="patient",
#             is_active=True,
#         )
#     )

# User.objects.bulk_create(patients)

# print("250 nice-looking patients created successfully 😎")


# print(build_user_system_summary())





