"""Mavjud bazani Dilsewer.uz brendiga o'tkazadi: python manage.py rebrand
Nom, bosh sahifa matnlari, pastki matn va qidiruv tavsifi yangilanadi.
Mahsulot, buyurtma, telefon, manzil, logotip va ranglarga tegmaydi."""
from django.core.management.base import BaseCommand
from api.models import SiteSettings, ContentBlock


def put(obj, field, values):
    for lang, v in zip(("uz", "ru", "en"), values):
        setattr(obj, f"{field}_{lang}", v)


class Command(BaseCommand):
    def add_arguments(self, p):
        p.add_argument("name", nargs="?", default="Dilsewer.uz")

    def handle(self, *a, name, **o):
        s, _ = SiteSettings.objects.get_or_create(pk=1)
        s.brand_name = name
        # faqat eski namuna havolalari o'chiriladi, o'zingiz yozganlari qoladi
        for f in ("instagram", "telegram"):
            if getattr(s, f).rstrip("/").endswith("/chok"):
                setattr(s, f, "")
        put(s, "hero_title", (name,) * 3)
        put(s, "footer", ("Sizning o'lchamingizga tikilgan kiyimlar.", "Одежда, сшитая по вашим меркам.", "Clothes cut to your measurements."))
        put(s, "meta", (f"{name}: buyurtma asosida kiyim tikish.", f"{name}: пошив одежды на заказ.", f"{name}: made-to-order tailoring."))
        s.save()
        texts = {
            "hero": ((name,) * 3, ("Buyurtma asosida kiyim tikish. Model va matoni tanlang, biz o'lchamingizga moslab tikamiz.", "Пошив одежды на заказ. Выберите модель и ткань, а мы сошьём по вашим меркам.", "Made-to-order tailoring. Pick a model and fabric, and we sew it to your measurements.")),
            "about": (("Ustaxona haqida", "О мастерской", "About the workshop"), ("Bichishdan oxirgi dazmolgacha hammasi bir joyda bajariladi.", "От кроя до утюга всё делается в одном месте.", "From cutting to pressing, everything happens in one place.")),
            "cta": (("Qanday kiyim kerak?", "Какая вещь вам нужна?", "What would you like made?"), ("G'oyangizni yozing, mato va model bo'yicha maslahat beramiz.", "Опишите идею, мы подскажем ткань и фасон.", "Tell us your idea and we'll suggest fabric and cut.")),
        }
        for key, (title, text) in texts.items():
            b = ContentBlock.objects.filter(key=key).first()
            if b:
                put(b, "title", title)
                put(b, "text", text)
                b.save()
        self.stdout.write(f"Tayyor: {name}")
