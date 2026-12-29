"""Sayt kontentining boshlang'ich qiymatlari (bir marta ishga tushiriladi, mavjudini o'zgartirmaydi): python manage.py init_site"""
from django.core.management.base import BaseCommand
from api.models import *

def tr(uz, ru, en, f): return {f + "_uz": uz, f + "_ru": ru, f + "_en": en}

class Command(BaseCommand):
    def handle(self, *a, **o):
        s, _ = SiteSettings.objects.get_or_create(pk=1)
        if not s.footer_uz:
            s.address_uz, s.address_ru, s.address_en = "Toshkent shahri", "г. Ташкент", "Tashkent"
            s.footer_uz, s.footer_ru, s.footer_en = "Sizning o'lchamingizga tikilgan kiyimlar.", "Одежда, сшитая по вашим меркам.", "Clothes cut to your measurements."
            s.meta_uz, s.meta_ru, s.meta_en = "Dilsewer.uz: buyurtma asosida kiyim tikish.", "Dilsewer.uz: пошив одежды на заказ.", "Dilsewer.uz: made-to-order tailoring."
            s.save()
        for i, (k, uz, ru, en) in enumerate([("home", "Bosh", "Главная", "Home"), ("shop", "Katalog", "Каталог", "Shop"), ("blog", "Blog", "Блог", "Blog"), ("contact", "Aloqa", "Контакты", "Contact")]):
            MenuItem.objects.get_or_create(key=k, defaults={**tr(uz, ru, en, "label"), "order": i})
        B = {"hero": (("Dilsewer.uz", "Dilsewer.uz", "Dilsewer.uz"),
                      ("Buyurtma asosida kiyim tikish. Model va matoni tanlang, biz o'lchamingizga moslab tikamiz.", "Пошив одежды на заказ. Выберите модель и ткань, а мы сошьём по вашим меркам.", "Made-to-order tailoring. Pick a model and fabric, and we sew it to your measurements."),
                      ("Katalogni ko'rish", "Смотреть каталог", "View catalog"), "/shop"),
             "about": (("Atelye haqida", "Об ателье", "About the atelier"), ("Har bir libosni ustalarimiz qo'lda tikadi. Naqsh va matoni siz bilan birga tanlaymiz.", "Каждое платье шьют вручную наши мастера. Узор и ткань выбираем вместе с вами.", "Every piece is sewn by hand. We choose the pattern and fabric together with you."), ("", "", ""), "/contact"),
             "steps": (("Buyurtma qanday ishlaydi", "Как проходит заказ", "How ordering works"), ("", "", ""), ("", "", ""), ""),
             "cta": (("Libosingizni birga o'ylab topamiz", "Придумаем ваш наряд вместе", "Let's design your outfit together"), ("Xabar qoldiring, ustamiz siz bilan bog'lanadi.", "Оставьте сообщение, мастер свяжется с вами.", "Leave a message and our tailor will contact you."), ("Bog'lanish", "Связаться", "Contact us"), "/contact")}
        for k, (t, x, b, link) in B.items():
            ContentBlock.objects.get_or_create(key=k, defaults={**tr(*t, "title"), **tr(*x, "text"), **tr(*b, "button"), "button_link": link})
        if not Step.objects.exists():
            for i, (t, x) in enumerate([(("Tanlaysiz", "Выбираете", "Choose"), ("Katalogdan model va matoni tanlang.", "Выберите модель и ткань в каталоге.", "Pick a model and fabric from the catalog.")),
                                        (("O'lchaymiz", "Снимаем мерки", "Measure"), ("Atelyeda yoki video orqali o'lcham olamiz.", "Снимаем мерки в ателье или по видео.", "We take measurements in person or by video.")),
                                        (("Tikamiz", "Шьём", "Sew"), ("Ustalar libosni qo'lda tikadi.", "Мастера шьют наряд вручную.", "Our tailors sew the outfit by hand.")),
                                        (("Topshiramiz", "Передаём", "Deliver"), ("Tayyor libosni berib yoki yetkazib beramiz.", "Передаём готовый наряд или доставляем.", "We hand over or deliver the finished outfit."))]):
                Step.objects.create(order=i, **tr(*t, "title"), **tr(*x, "text"))
        self.stdout.write("Tayyor")
