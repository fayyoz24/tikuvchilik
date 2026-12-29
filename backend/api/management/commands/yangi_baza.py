"""
Do'kon ma'lumotlarini TOZALAYDI va real hayotga o'xshash ma'lumotlar bilan TO'LDIRADI.

Ishlatish (backend papkasida):
    python manage.py yangi_baza --yes

Nimalar o'chadi:  mahsulotlar, kategoriyalar, buyurtmalar, blog maqolalari, xabarlar, mijozlar fikrlari,
                  oddiy xaridor akkauntlari va media/products, media/blog ichidagi rasmlar.
Nimalar QOLADI:   admin akkauntlari, sayt sozlamalari (logotip, telefon, ranglar), menyu, sayt bloklari, bosqichlar.

Qo'shimcha:
    --hammasi       sayt sozlamalari, menyu va bloklarni ham boshlang'ich holatga qaytaradi
    --buyurtmasiz   soxta buyurtma, xabar va xaridorlarni qo'shmaydi
"""
import io
import random
import shutil
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from api.illustrate import cover_image, product_image
from api.models import *

# ---------------------------------------------------------------- bo'limlar
CATS = [
    ("kostyum", "Kostyum va shim", "Костюмы и брюки", "Suits and trousers"),
    ("ayollar", "Ayollar kiyimlari", "Женская одежда", "Women's clothing"),
    ("toy", "To'y liboslari", "Свадебные наряды", "Wedding outfits"),
    ("forma", "Forma va ish kiyimi", "Форма и спецодежда", "Uniforms and workwear"),
    ("uy", "Parda va uy tekstili", "Шторы и домашний текстиль", "Curtains and home textiles"),
    ("tamir", "Ta'mirlash va moslash", "Ремонт и подгонка", "Repairs and alterations"),
]

# Bo'lim bo'yicha umumiy ma'lumot (muddat, shartlar)
CAT_INFO = {
    "kostyum": ("Narx ish haqi va asosiy mato bilan, boshlang'ich. Tikish 7–12 kun, bitta primerka.",
                "Цена начальная, с работой и базовой тканью. Пошив 7–12 дней, одна примерка.",
                "Starting price with labour and basic fabric. 7–12 days, one fitting."),
    "ayollar": ("Narx boshlang'ich. O'lchamingizga 5–10 kunda tikamiz, matoni o'zingiz olib kelishingiz ham mumkin.",
                "Начальная цена. Шьём по меркам за 5–10 дней, можно со своей тканью.",
                "Starting price. Made to measure in 5–10 days; you may bring your own fabric."),
    "toy": ("Narx boshlang'ich. To'ydan kamida 1–2 oy oldin buyurtma bering, ikki marta primerka qilinadi.",
            "Начальная цена. Заказывайте за 1–2 месяца до свадьбы, две примерки.",
            "Starting price. Order 1–2 months before the wedding; two fittings."),
    "forma": ("Narx bir dona uchun. Jamoa buyurtmasida son va logotipga qarab kelishiladi.",
              "Цена за штуку. Для коллективных заказов зависит от количества и логотипа.",
              "Price per piece. Team orders depend on quantity and logo."),
    "uy": ("Narx boshlang'ich. O'lchamni joyiga borib olamiz, yakuniy narx o'lchamga bog'liq.",
           "Начальная цена. Замер на месте, итог зависит от размеров.",
           "Starting price. We measure on site; the total depends on size."),
    "tamir": ("Narx boshlang'ich. Odatda 1–3 kunda tayyor bo'ladi.",
              "Начальная цена. Обычно готово за 1–3 дня.",
              "Starting price. Usually ready in 1–3 days."),
}

# (bo'lim, uz, ru, en, narx (MING so'mda), rang, shakl, mato naqshi)
PRODUCTS = [
    ("kostyum", "Erkaklar klassik kostyumi", "Мужской классический костюм", "Men's classic suit", 950, "#1f2a44", "jacket", "plain"),
    ("kostyum", "Klassik shim", "Классические брюки", "Classic trousers", 180, "#3a3a40", "pants", "plain"),
    ("kostyum", "Ayollar pidjagi", "Женский пиджак", "Women's blazer", 420, "#7a4a5a", "jacket", "plain"),
    ("ayollar", "Kundalik ko'ylak", "Повседневное платье", "Everyday dress", 160, "#3b6ea5", "dress", "plain"),
    ("ayollar", "Plisse yubka", "Юбка в складку", "Pleated skirt", 130, "#5a6b52", "skirt", "plain"),
    ("ayollar", "Atlas ko'ylak", "Атласное платье", "Satin dress", 220, "#a8324f", "dress", "satin"),
    ("toy", "Kelin ko'ylagi", "Свадебное платье", "Wedding dress", 2500, "#e8d9b5", "bridal", "satin"),
    ("toy", "Kuyov kostyumi", "Костюм жениха", "Groom's suit", 1400, "#17171c", "jacket", "plain"),
    ("toy", "Zarbof chopon", "Чапан из парчи", "Brocade chapan", 450, "#2f4f2f", "robe", "brocade"),
    ("forma", "Maktab formasi (nimcha)", "Школьная форма (жилет)", "School uniform vest", 120, "#22386b", "vest", "plain"),
    ("forma", "Ofis ko'ylagi", "Офисная рубашка", "Office shirt", 140, "#dfe6ee", "shirt", "plain"),
    ("forma", "Oshpaz va sotuvchi fartugi", "Фартук повара и продавца", "Work apron", 70, "#8a3b2a", "apron", "plain"),
    ("uy", "Parda tikish", "Пошив штор", "Curtain sewing", 200, "#b8935a", "curtain", "satin"),
    ("tamir", "Shim yoki yubka kaltalashtirish", "Укоротить брюки или юбку", "Hemming", 25, "#4a5a70", "pants", "plain"),
    ("tamir", "Zamok (molniya) almashtirish", "Замена молнии", "Zip replacement", 35, "#6b4a3a", "jacket", "plain"),
    ("tamir", "Kiyimni o'lchamga moslash", "Подгонка одежды по фигуре", "Resizing", 60, "#5f4b7a", "dress", "plain"),
]

# ---------------------------------------------------------------- maqolalar
POSTS = [
    ("O'lchamni qanday to'g'ri olish kerak", "Как правильно снять мерки", "How to take measurements",
     "Yaxshi bichim to'g'ri o'lchamdan boshlanadi. Yupqa kiyimda tik turing va lentani tortib yubormang.\n\n"
     "Asosiy o'lchamlar: ko'krak, bel, son aylanasi, yelka kengligi va yeng uzunligi.\n\n"
     "Ikkilansangiz, ustaxonaga keling yoki video orqali birga o'lchaymiz."),
    ("Matoni tanlashda nimaga qarash kerak", "Как выбрать ткань", "How to choose fabric",
     "Kundalik kiyim uchun nafas oladigan paxta va zig'ir qulay. Kostyum uchun jun aralash mato shaklini yaxshi saqlaydi.\n\n"
     "Matoni g'ijimlab ko'ring: tez tekislansa, kiyimda ham kamroq g'ijimlanadi.\n\n"
     "Ba'zi matolar yuvilganda kirishadi, shuning uchun bichishdan oldin namlab olish foydali."),
    ("To'y libosiga qachon buyurtma berish kerak", "Когда заказывать свадебный наряд", "When to order a wedding outfit",
     "To'ydan kamida 1–2 oy oldin keling. Model, mato va ikki primerka uchun vaqt kerak bo'ladi.\n\n"
     "To'y mavsumida navbat ko'payadi, shuning uchun ertaroq yozilgan ma'qul."),
    ("Eski kiyimga yangi hayot", "Новая жизнь старой одежды", "Give old clothes a new life",
     "Kalta qilish, toraytirish yoki zamokni almashtirish yangi kiyim olishdan ancha arzonga tushadi.\n\n"
     "Kiyimni ustaga yuvilgan holda va birga kiyadigan poyabzalingiz bilan olib keling."),
    ("Jamoa uchun forma buyurtma qilish", "Заказ формы для команды", "Ordering team uniforms",
     "Avval xodimlar soni, o'lchamlar va logotipni aniqlang.\n\n"
     "To'liq partiyadan oldin bitta namuna tiktirib ko'ring: kamchiliklarni shu bosqichda tuzatish oson."),
]

# ---------------------------------------------------------------- buyurtma / xabar uchun
NAMES = ["Dilnoza Karimova", "Aziz Yusupov", "Madina Rahimova", "Jasur Toshmatov", "Sevara Aliyeva",
         "Bobur Ergashev", "Nigora Sattorova", "Sardor Mirzayev", "Malika Qodirova", "Otabek Nazarov",
         "Zarina Abdullayeva", "Rustam Xolmatov", "Feruza Normatova", "Ulug'bek Hamidov", "Shahnoza Ismoilova"]
ADDR = ["Toshkent sh., Chilonzor tumani, 9-kvartal, 47-uy", "Toshkent sh., Yunusobod tumani, 4-mavze, 12-uy",
        "Toshkent sh., Mirzo Ulug'bek tumani, Buyuk Ipak Yo'li ko'chasi, 88-uy",
        "Samarqand sh., Registon ko'chasi, 23-uy", "Farg'ona sh., Mustaqillik ko'chasi, 8-uy",
        "Buxoro sh., Navoiy ko'chasi, 15-uy", "Andijon sh., Bobur shoh ko'chasi, 31-uy",
        "Namangan sh., Uychi ko'chasi, 5-uy", "Qarshi sh., Mustaqillik ko'chasi, 1-uy", "Nukus sh., Berdaq ko'chasi, 40-uy"]
NOTES = ["", "", "", "Soat 18:00 dan keyin yetkazing", "Kelishdan oldin qo'ng'iroq qiling",
         "Sovg'a uchun, chiroyli o'rab bering", "Domofon ishlamaydi, qo'ng'iroq qiling"]
MSGS = [
    "Assalomu alaykum! O'z matom bilan kostyum tiktirsam bo'ladimi?",
    "Kelin ko'ylagini bir oyda tikib bera olasizlarmi?",
    "20 ta xodimga forma kerak, logotip bilan. Narxi qancha bo'ladi?",
    "Shimni kaltalashtirish bir kunda bo'ladimi?",
    "Parda uchun uyga kelib o'lcham olasizlarmi?",
    "Buyurtmam qachon tayyor bo'lishini bilsam bo'ladimi?",
    "Ustaxona shanba kuni ishlaydimi?",
    "Maktab formasini boshqa rangda tikib berasizlarmi?",
]
OPERATORS = ["90", "91", "93", "94", "95", "97", "98", "99", "33", "88"]


def phone():
    n = f"{random.randint(0, 9999999):07d}"
    return f"+998 {random.choice(OPERATORS)} {n[:3]} {n[3:5]} {n[5:]}"


# ---------------------------------------------------------------- buyuruq
class Command(BaseCommand):
    help = "Bazani tozalaydi va real hayotga o'xshash ma'lumotlar bilan to'ldiradi (--yes kerak)"

    def add_arguments(self, p):
        p.add_argument("--yes", action="store_true", help="Tasdiqlash. Busiz hech narsa o'chmaydi")
        p.add_argument("--hammasi", action="store_true",
                       help="Sayt sozlamalari, menyu va bloklarni ham boshlang'ich holatga qaytaradi")
        p.add_argument("--buyurtmasiz", action="store_true",
                       help="Soxta buyurtma, xabar va xaridorlarni qo'shmaydi")

    def handle(self, *a, **o):
        if not o["yes"]:
            self.stdout.write(self.style.WARNING(
                "DIQQAT! Bu buyruq mahsulot, buyurtma, maqola, xabar va rasmlarni O'CHIRIB yuboradi.\n"
                "Admin akkauntlari va sayt sozlamalari (logotip, telefon, matnlar) qoladi.\n"
                "Davom etish uchun yana shunday yozing:\n"
                "    python manage.py yangi_baza --yes"))
            return
        from django.core.management import call_command
        call_command("migrate", verbosity=0)  # baza bo'lmasa, yaratadi
        call_command("init_site")             # menyu, matnlar, bosqichlar
        random.seed(2026)
        now = timezone.now()
        self._clear(o["hammasi"])
        with transaction.atomic():
            self._settings(o["hammasi"])
            cats = {s: Category.objects.create(slug=s, name_uz=u, name_ru=r, name_en=e) for s, u, r, e in CATS}
            self._products(cats, now)
            self._posts(now)
            self._testimonials()
            self._hero_image()
            if not o["buyurtmasiz"]:
                self._shop_life(now)
        self.stdout.write(self.style.SUCCESS(
            f"Tayyor: {Category.objects.count()} bo'lim, {Product.objects.count()} mahsulot, "
            f"{Post.objects.count()} maqola, {Order.objects.count()} buyurtma, "
            f"{ContactMessage.objects.count()} xabar, {Testimonial.objects.count()} fikr. Admin akkauntlari va sayt sozlamalari saqlandi."))

    # -- tozalash
    def _clear(self, everything):
        models = [OrderItem, Order, ProductImage, Product, Category, Post, ContactMessage, Testimonial]
        if everything:
            models += [SiteSettings, MenuItem, ContentBlock, Step]
        for m in models:
            m.objects.all().delete()
        User.objects.filter(is_staff=False, is_superuser=False).delete()
        for sub in ("products", "blog"):
            shutil.rmtree(Path(settings.MEDIA_ROOT) / sub, ignore_errors=True)
        self.stdout.write("Eski ma'lumotlar va rasmlar o'chirildi.")

    # -- sayt sozlamalari (mavjudini buzmaydi)
    def _settings(self, everything):
        s, created = SiteSettings.objects.get_or_create(pk=1)
        if created or everything:
            s.brand_name = s.brand_name or "Dilsewer.uz"
            s.phone, s.whatsapp = "+998 90 123 45 67", "+998901234567"
            s.work_hours = "Dushanba – Shanba: 9:00 – 18:00 (yakshanba dam olish kuni)"
            s.instagram, s.telegram = "", ""
            s.footer_uz = ""  # init_site shularni to'ldiradi
            s.save()
        if (s.stat_products, s.stat_clients, s.stat_masters) in ((500, 1200, 50), (180, 950, 14)):
            s.show_stats = False  # namuna raqamlar saytda ko'rinmasin
            s.save()
        call_command("init_site", stdout=io.StringIO())  # menyu, bloklar, bosqichlar, manzil va matnlar (mavjudini o'zgartirmaydi)
        if everything:
            s.address_uz, s.address_ru, s.address_en = ("Toshkent sh., Chilonzor tumani, Chilonzor-9, 47-uy",
                "г. Ташкент, Чиланзарский р-н, Чиланзар-9, д. 47", "47 Chilonzor-9, Chilonzor district, Tashkent")
            s.save()

    # -- mahsulotlar
    def _products(self, cats, now):
        for i, (c, uz, ru, en, price, color, shape, pattern) in enumerate(PRODUCTS):
            info = CAT_INFO[c]
            p = Product(
                category=cats[c], name_uz=uz, name_ru=ru, name_en=en,
                description_uz=info[0], description_ru=info[1], description_en=info[2],
                price=price, is_featured=i in (0, 3, 6, 9))
            # yangi fayl: models.py uni kichraytirib WebP qiladi
            p.image = ContentFile(product_image(shape, pattern, color, 0), name=f"p{i}.jpg")
            p.save()
            for k in (1, 2):  # 1 = yaqin plan, 2 = mato namunasi
                ProductImage(product=p, image=ContentFile(product_image(shape, pattern, color, k), name=f"p{i}_{k}.jpg")).save()
            Product.objects.filter(pk=p.pk).update(created=now - timedelta(days=random.randint(2, 120)))

    # -- maqolalar
    def _posts(self, now):
        for i, (uz, ru, en, body) in enumerate(POSTS):
            p = Post(title_uz=uz, title_ru=ru, title_en=en, body_uz=body, published=True,
                     cover=ContentFile(cover_image(i), name=f"b{i}.jpg"))
            p.save()
            Post.objects.filter(pk=p.pk).update(created=now - timedelta(days=9 * i + 4))

    # -- mijozlar fikrlari: faqat shablon, saytda yashirin. Haqiqiy fikr kelganda almashtiring
    def _testimonials(self):
        for i, text in enumerate(("Bu yerga haqiqiy mijozning kostyum haqidagi fikrini yozing.",
                                  "Bu yerga haqiqiy mijozning ta'mirlash xizmati haqidagi fikrini yozing.")):
            Testimonial.objects.create(name="Namuna", text_uz=text, order=i, is_active=False)

    # -- bosh sahifa rasmi (faqat bo'sh bo'lsa)
    def _hero_image(self):
        hero = ContentBlock.objects.filter(key="hero").first()
        if hero and not hero.image:
            hero.image = ContentFile(product_image("jacket", "plain", "#1f2a44", 0), name="hero.jpg")
            hero.save()

    # -- buyurtma, xabar, xaridorlar
    def _shop_life(self, now):
        users = []
        for nm in NAMES[:7]:
            u = User(username=f"+99890{sum(map(ord, nm)):07d}", first_name=nm.split()[0])
            u.set_unusable_password()  # sinov akkaunti: parol bilan kirib bo'lmaydi (xavfsiz)
            u.save()
            users.append(u)
        prods = list(Product.objects.filter(in_stock=True))
        for _ in range(28):
            days = random.choice([0, 0, 1, 1, 2, 3, 5, 8, 12, 18, 25, 33, 45, 58])
            if days <= 2:
                status = random.choice(["new", "new", "processing"])
            elif days <= 9:
                status = random.choice(["processing", "shipped", "shipped"])
            else:
                status = random.choice(["done", "done", "done", "done", "cancelled"])
            o = Order.objects.create(
                user=random.choice(users + [None, None]), name=random.choice(NAMES), phone=phone(),
                address=random.choice(ADDR), note=random.choice(NOTES), status=status)
            total = 0
            for p in random.sample(prods, random.choice([1, 1, 1, 2, 2, 3])):
                q = random.choice([1, 1, 1, 2])
                OrderItem.objects.create(order=o, product=p, qty=q, price=p.price)
                total += p.price * q
            Order.objects.filter(pk=o.pk).update(
                total=total, created=now - timedelta(days=days, hours=random.randint(0, 10), minutes=random.randint(0, 59)))
        for i, text in enumerate(MSGS):
            nm = NAMES[(i * 2) % len(NAMES)]
            days = [0, 1, 2, 4, 6, 10, 15, 20][i]
            m = ContactMessage.objects.create(
                name=nm, phone=phone() if i % 2 == 0 else "", message=text, is_read=days >= 6)
            ContactMessage.objects.filter(pk=m.pk).update(created=now - timedelta(days=days, hours=random.randint(0, 12)))
