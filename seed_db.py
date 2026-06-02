import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "demo.settings")
django.setup()

from core.models import User, BidStatus, PaymentType

def seed():
    # Admin user
    if not User.objects.filter(username="Admin").exists():
        admin = User(username="Admin", is_superuser=True, is_staff=True)
        admin.set_password("KorokNET")
        admin.save()
        print("Admin user created")

    # Statuses
    statuses = ["Новая", "Идет обучение", "Обучение завершено"]
    for idx, caption in enumerate(statuses, start=1):
        status, created = BidStatus.objects.get_or_create(id=idx, defaults={"caption": caption})
        if not created and status.caption != caption:
            status.caption = caption
            status.save()

    print("Statuses verified")

    # Payment types
    payments = ["Наличными", "Переводом по номеру телефона"]
    for caption in payments:
        PaymentType.objects.get_or_create(caption=caption)

    print("Payments verified")

if __name__ == "__main__":
    seed()
