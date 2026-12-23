"""Brend nomi va asosiy matnlarni yangilaydi: python manage.py rebrand "Nomi"  (mahsulot va buyurtmalarga tegmaydi)"""
from django.core.management.base import BaseCommand
from api.models import SiteSettings, ContentBlock

class Command(BaseCommand):
    def add_arguments(self, p):
        p.add_argument("name", nargs="?", default="Chok")

    def handle(self, *a, name, **o):
        def put(obj, field, uz, ru, en):
            for lang, v in zip(("uz", "ru", "en"), (uz, ru, en)):
                setattr(obj, f"{field}_{lang}", v)

        s, _ = SiteSettings.objects.get_or_create(pk=1)
        s.brand_name, s.instagram, s.telegram = name, "", ""
        put(s, "footer", "Sizning o'lchamingizga tikilgan kiyimlar.", "Одежда, сшитая по вашим меркам.", "Clothes cut to your measurements.")
        put(s, "meta", f"{name}: buyurtma asosida kiyim tikish.", f"{name}: пошив одежды на заказ.", f"{name}: made-to-order tailoring.")
        s.save()
        texts = {
            "hero": ((name, name, name), ("Har bir chok sizning o'lchamingizga. Model tanlang, qolganini ustaxona bajaradi.", "Каждый шов по вашим меркам. Выберите модель, остальное сделает мастерская.", "Every seam fits you. Pick a model and the workshop does the rest.")),
            "about": (("Ustaxona haqida", "О мастерской", "About the workshop"), ("Bichishdan oxirgi dazmolgacha hammasi bir joyda bajariladi.", "От кроя до утюга всё делается в одном месте.", "From cutting to pressing, everything happens in one place.")),
            "cta": (("Qanday kiyim kerak?", "Какая вещь вам нужна?", "What would you like made?"), ("G'oyangizni yozing, mato va model bo'yicha maslahat beramiz.", "Опишите идею, мы подскажем ткань и фасон.", "Tell us your idea and we'll suggest fabric and cut.")),
        }
        for key, (title, text) in texts.items():
            b = ContentBlock.objects.filter(key=key).first()
            if b:
                put(b, "title", *title); put(b, "text", *text); b.save()
        self.stdout.write(f"Tayyor: {name}")
