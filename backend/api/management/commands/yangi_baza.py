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
    ("ayollar", "Ayollar kiyimlari", "Женская одежда", "Women's clothing"),
    ("erkaklar", "Erkaklar kiyimlari", "Мужская одежда", "Men's clothing"),
    ("bolalar", "Bolalar kiyimlari", "Детская одежда", "Kids' clothing"),
    ("bosh", "Bosh kiyimlar", "Головные уборы", "Headwear"),
    ("poyabzal", "Poyabzal", "Обувь", "Footwear"),
]

# Bo'lim bo'yicha umumiy ma'lumot (o'lcham, muddat, parvarish)
CAT_INFO = {
    "ayollar": (
        "O'lchamlar: S, M, L, XL. Individual o'lcham bo'yicha 10–14 kunda tikib beramiz. Qo'lda, sovuq suvda yuving.",
        "Размеры: S, M, L, XL. Индивидуальный пошив по вашим меркам за 10–14 дней. Стирка ручная, в холодной воде.",
        "Sizes: S, M, L, XL. Made to measure in 10–14 days. Hand wash in cold water."),
    "erkaklar": (
        "O'lchamlar: 46–58. Buyurtma bo'yicha 7–12 kunda tikib beramiz. Quruq tozalash tavsiya etiladi.",
        "Размеры: 46–58. Пошив на заказ за 7–12 дней. Рекомендуется химчистка.",
        "Sizes: 46–58. Made to order in 7–12 days. Dry cleaning recommended."),
    "bolalar": (
        "Yoshi: 2 yoshdan 12 yoshgacha. Tayyor o'lchamlar bor, individual tikish 5–7 kun. Mato terini qitiqlamaydi.",
        "Возраст: от 2 до 12 лет. Есть готовые размеры, индивидуальный пошив 5–7 дней. Ткань мягкая для кожи.",
        "Ages 2 to 12. Ready sizes available, custom tailoring takes 5–7 days. Soft on the skin."),
    "bosh": (
        "Bosh o'lchami: 54–60 sm. Do'ppi qo'lda tikilgan, har biri o'ziga xil. Namdan va quyoshdan asrang.",
        "Размер головы: 54–60 см. Тюбетейка сшита вручную, каждая уникальна. Берегите от влаги и солнца.",
        "Head size: 54–60 cm. Hand-stitched, each piece is unique. Keep away from damp and direct sun."),
    "poyabzal": (
        "O'lchamlar: 36–45. Qo'lda tikilgan. Qo'ng'ir va qora rangda. Namlanganda quruq joyda quriting.",
        "Размеры: 36–45. Ручная работа. Коричневый и чёрный цвета. При намокании сушите в сухом месте.",
        "Sizes: 36–45. Handmade. Brown and black. If wet, dry in a dry place."),
}

# (bo'lim, uz, ru, en, narx (MING so'mda: 195 = 195 000 so'm), eski narx, rang, (mato uz, ru, en))
PRODUCTS = [
    ("ayollar", "Oltin atlas ko'ylak", "Платье из золотого атласа", "Golden satin dress", 195, None, "#c9a24a",
     ("Zich atlas matodan, oltin rangli naqshli", "Из плотного атласа с золотистым узором", "Dense satin with a golden pattern")),
    ("ayollar", "Milliy shoyi ko'ylak", "Национальное платье из шёлка", "Traditional silk dress", 155, 180, "#3b6ea5",
     ("Tabiiy shoyi matodan", "Из натурального шёлка", "Natural silk")),
    ("ayollar", "Ikat ko'ylak 'Gulnoza'", "Платье икат «Гулноза»", "Ikat dress 'Gulnoza'", 210, None, "#a8324f",
     ("Qo'lda bo'yalgan ikat (abrbandi) matodan", "Из ткани икат ручной окраски", "Hand-dyed ikat fabric")),
    ("ayollar", "Zardo'zi nimcha", "Жилет с золотым шитьём", "Gold-embroidered vest", 175, None, "#8a1c2b",
     ("Baxmal ustiga qo'lda zardo'zi tikilgan", "Бархат с ручной золотой вышивкой", "Velvet with hand gold embroidery")),
    ("ayollar", "Bekasam adras ko'ylak", "Платье из бекасама", "Bekasam adras dress", 140, 160, "#6b3fa0",
     ("Marg'ilon bekasam adrasidan", "Из ферганского бекасама", "Fergana bekasam adras")),
    ("ayollar", "Kelin libosi", "Свадебный наряд невесты", "Bridal outfit", 890, 990, "#e8d9b5",
     ("Zarbof va tilla ip bilan, 3–4 hafta ichida tikiladi", "Парча и золотая нить, шьётся 3–4 недели", "Brocade and gold thread, made in 3–4 weeks")),
    ("erkaklar", "Milliy adras to'n", "Национальный халат из адраса", "Traditional adras robe", 120, None, "#d4a017",
     ("Adras matodan, paxtali astarli", "Из адраса, на хлопковой подкладке", "Adras fabric with cotton lining")),
    ("erkaklar", "Zarbof chopon", "Чапан из парчи", "Brocade chapan", 260, None, "#2f4f2f",
     ("Zarbof matodan, ichi paxtali", "Из парчи, внутри хлопок", "Brocade with cotton padding")),
    ("erkaklar", "Oq milliy ko'ylak", "Белая национальная рубашка", "White national shirt", 85, None, "#d8d3c8",
     ("100% paxta, yoqasi qo'lda naqshlangan", "100% хлопок, воротник вышит вручную", "100% cotton, hand-embroidered collar")),
    ("erkaklar", "Belbog' (kamar)", "Пояс-белбог", "Belbog sash", 35, None, "#b5651d",
     ("Ipak aralash mato, uzunligi 220 sm", "Шёлковая смесь, длина 220 см", "Silk blend, length 220 cm")),
    ("bolalar", "Qizlar uchun atlas ko'ylak", "Атласное платье для девочки", "Girls' satin dress", 95, 110, "#d9778f",
     ("Yumshoq atlas, ichi astarli", "Мягкий атлас на подкладке", "Soft satin, lined")),
    ("bolalar", "O'g'il bola chopon to'plami", "Комплект чапан для мальчика", "Boys' chapan set", 110, None, "#1f5f5b",
     ("Chopon, ko'ylak va do'ppi to'plami", "Чапан, рубашка и тюбетейка", "Chapan, shirt and skullcap set")),
    ("bolalar", "Bolalar do'ppisi", "Детская тюбетейка", "Kids' skullcap", 25, None, "#c0392b",
     ("Paxta mato, qo'lda tikilgan", "Хлопок, ручная работа", "Cotton, hand-stitched")),
    ("bosh", "Chust do'ppisi", "Чустская тюбетейка", "Chust skullcap", 45, None, "#1b1b1b",
     ("Qora baxmal ustiga oq naqsh (chust uslubi)", "Чёрный бархат с белым узором (чустский стиль)", "Black velvet with white pattern (Chust style)")),
    ("bosh", "Marg'ilon do'ppisi", "Ферганская тюбетейка", "Fergana skullcap", 60, None, "#2e6f40",
     ("Rangli ipak ip bilan qo'lda tikilgan", "Расшита вручную цветным шёлком", "Hand-stitched with coloured silk")),
    ("bosh", "Ro'mol (zarbof)", "Платок из парчи", "Brocade scarf", 70, 85, "#9c5b99",
     ("Zarbof mato, o'lchami 90×90 sm", "Парча, размер 90×90 см", "Brocade, size 90×90 cm")),
    ("poyabzal", "Mahsi (charm poyabzal)", "Махси (кожаная обувь)", "Mahsi leather shoes", 130, None, "#5c3a21",
     ("Tabiiy charm, rezina taglik", "Натуральная кожа, резиновая подошва", "Natural leather, rubber sole")),
    ("poyabzal", "Kavush", "Кавуш", "Kavush slippers", 75, None, "#3a2a1a",
     ("Tabiiy charm, qo'lda tikilgan", "Натуральная кожа, ручная работа", "Natural leather, handmade")),
]

# ---------------------------------------------------------------- maqolalar
POSTS = [
    ("Zamonaviy o'zbek milliy modasi: an'ana va zamonaviylik uyg'unligi",
     "Современная узбекская мода: гармония традиций и современности",
     "Modern Uzbek fashion: tradition meets modernity",
     "Bugun milliy kiyimlar faqat bayramlarda kiyiladigan libos emas. Yosh dizaynerlar adras va atlasdan kundalik ko'ylaklar, yengil chopon va zamonaviy kostyumlar tikmoqda.\n\n"
     "Eng muhim o'zgarish: bichim. Eski uslubdagi keng liboslar o'rniga tanaga yarashadigan, ammo milliy naqshni saqlagan modellar paydo bo'ldi.\n\n"
     "Biz atelyemizda har bir buyurtmani mijozning o'lchamiga qarab tikamiz. Shuning uchun bir xil ko'ylakning o'zi ham har kimda boshqacha yarashadi."),
    ("Adras — qadimiy san'at va zamonaviy moda",
     "Адрас — древнее искусство и современная мода",
     "Adras: an ancient craft in modern fashion",
     "Adras — ipak va paxta ipidan to'qiladigan, yorqin naqshli mato. Marg'ilon ustalari uni asrlar davomida qo'lda to'qib kelishgan.\n\n"
     "Haqiqiy adrasni ajratish oson: u yengil, yaltiroq, ikki tomoni ham tekis. Soxta matolar ko'pincha qattiq va tez g'ijimlanadi.\n\n"
     "Adrasdan tikilgan kiyimni qo'lda, sovuq suvda yuving va soyada quriting. Shunda rangi yillar davomida o'chmaydi."),
    ("O'zbek milliy naqshlari va ularning ma'nosi",
     "Узбекские национальные узоры и их значение",
     "Uzbek national patterns and their meaning",
     "Har bir naqshning o'z ma'nosi bor. Bodom naqshi — barakat, pechak — mustahkam oila, anor — mo'l hosil va farzandlilik ramzi.\n\n"
     "Do'ppilarda, suzanalarda va adras matolarida bu naqshlar asrlar davomida qaytarilib keladi. Ustalar ularni otadan o'g'ilga o'rgatadi.\n\n"
     "Buyurtma berayotganda xohlagan naqshingizni tanlashingiz mumkin. Biz uning ma'nosini ham aytib beramiz."),
    ("Do'ppi tanlash bo'yicha maslahatlar",
     "Советы по выбору тюбетейки",
     "How to choose a doppi",
     "Do'ppi tanlashdan oldin bosh o'lchamini o'lchang: mezon lentasini peshonadan 2 sm yuqoridan aylantiring.\n\n"
     "Chust do'ppisi qora fonda oq naqsh bilan, Marg'ilon do'ppisi esa rangdor ip bilan tikiladi. Kundalik kiyish uchun yengilroq, to'y uchun esa naqshi boyroq do'ppi mos keladi.\n\n"
     "Do'ppini yuvmang. Changini yumshoq cho'tka bilan tozalab, qutida saqlang."),
    ("Kelin libosi: to'y uchun qanday tanlash kerak",
     "Свадебный наряд: как выбрать для торжества",
     "The bridal outfit: how to choose for your wedding",
     "Kelin libosini to'ydan kamida 2 oy oldin buyurtma bering. Zarbof va zardo'zi ishlari 3–4 hafta vaqt oladi, sinab ko'rish uchun yana 1–2 hafta kerak bo'ladi.\n\n"
     "Avval rangni tanlang. An'anaviy oq va krem ranglar bilan birga, oltin va qizil ohanglar ham juda mashhur.\n\n"
     "Atelyega kelib, o'lchamdan oldin xohishingizni aytsangiz kifoya. Qolganini ustalarimiz maslahat bilan hal qilamiz."),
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
    "Assalomu alaykum! Kelin libosini buyurtma asosida tikib berasizlarmi? Muddati qancha bo'ladi?",
    "Mahsulotlarni Samarqandga yetkazib berasizlarmi? Yetkazish narxi qancha?",
    "Ko'ylakning XL o'lchami bormi? Narxi o'zgarmaydimi?",
    "Ulgurji narxda 50 dona do'ppi olmoqchiman. Qanday shartlar bor?",
    "Buyurtmam 3 kundan beri kelmadi, tekshirib bera olasizlarmi?",
    "Sizlar bilan hamkorlik qilmoqchimiz. Do'konimizga mahsulot yetkazib bera olasizlarmi?",
    "Atelyeningiz qayerda joylashgan? Shanba kuni borsam bo'ladimi?",
    "Rasmdagi chopon boshqa rangda ham bormi? Yashil rangni xohlardim.",
]
OPERATORS = ["90", "91", "93", "94", "95", "97", "98", "99", "33", "88"]


def phone():
    n = f"{random.randint(0, 9999999):07d}"
    return f"+998 {random.choice(OPERATORS)} {n[:3]} {n[3:5]} {n[5:]}"


# ---------------------------------------------------------------- rasm turi
# Mahsulot nomi -> (shakl, mato naqshi). Rasmlar chiziladi (foto emas): api/illustrate.py
LOOK = {
    "Oltin atlas ko'ylak": ("dress", "satin"), "Milliy shoyi ko'ylak": ("dress", "adras"),
    "Ikat ko'ylak 'Gulnoza'": ("dress", "ikat"), "Zardo'zi nimcha": ("vest", "zardozi"),
    "Bekasam adras ko'ylak": ("dress", "adras"), "Kelin libosi": ("bridal", "zardozi"),
    "Milliy adras to'n": ("robe", "adras"), "Zarbof chopon": ("robe", "brocade"),
    "Oq milliy ko'ylak": ("shirt", "plain"), "Belbog' (kamar)": ("belt", "adras"),
    "Qizlar uchun atlas ko'ylak": ("kids", "satin"), "O'g'il bola chopon to'plami": ("robe", "adras"),
    "Bolalar do'ppisi": ("doppi", "embroidery"), "Chust do'ppisi": ("doppi", "zardozi"),
    "Marg'ilon do'ppisi": ("doppi", "embroidery"), "Ro'mol (zarbof)": ("scarf", "brocade"),
    "Mahsi (charm poyabzal)": ("boot", "plain"), "Kavush": ("slipper", "plain"),
}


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
            s.brand_name = "Gulnoza Atelier"
            s.phone, s.whatsapp = "+998 90 123 45 67", "+998901234567"
            s.work_hours = "Dushanba – Shanba: 9:00 – 18:00 (yakshanba dam olish kuni)"
            s.instagram, s.telegram = "https://instagram.com/gulnozaatelier", "https://t.me/gulnozaatelier"
            s.stat_products, s.stat_clients, s.stat_masters = 180, 950, 14
            s.footer_uz = ""  # init_site shularni to'ldiradi
            s.save()
        call_command("init_site", stdout=io.StringIO())  # menyu, bloklar, bosqichlar, manzil va matnlar (mavjudini o'zgartirmaydi)
        if everything:
            s.address_uz, s.address_ru, s.address_en = ("Toshkent sh., Chilonzor tumani, Chilonzor-9, 47-uy",
                "г. Ташкент, Чиланзарский р-н, Чиланзар-9, д. 47", "47 Chilonzor-9, Chilonzor district, Tashkent")
            s.save()

    # -- mahsulotlar
    def _products(self, cats, now):
        for i, (c, uz, ru, en, price, old, color, mat) in enumerate(PRODUCTS):
            info = CAT_INFO[c]
            p = Product(
                category=cats[c], name_uz=uz, name_ru=ru, name_en=en,
                description_uz=f"{mat[0]}. {info[0]}", description_ru=f"{mat[1]}. {info[1]}",
                description_en=f"{mat[2]}. {info[2]}",
                price=price, old_price=old, in_stock=(i % 9 != 8),  # 2 tasi "tugagan"
                is_featured=i in (0, 2, 5, 7, 14, 16),
                badge="CHEGIRMA" if old else ("YANGI" if i in (3, 11, 15) else ""))
            shape, pattern = LOOK[uz]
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

    # -- mijozlar fikrlari
    def _testimonials(self):
        data = [
            ("Dilnoza K.", "Kelin libosini 3 haftada tikib berishdi. Matoni ham, naqshni ham o'zim tanladim. Juda chiroyli chiqdi, rahmat!",
             "Свадебный наряд сшили за 3 недели. Ткань и узор выбирала сама. Получилось очень красиво, спасибо!",
             "They made my bridal outfit in 3 weeks. I chose the fabric and pattern myself. It turned out beautiful, thank you!"),
            ("Madina R.", "Ikat ko'ylakni o'lchamimga qarab tikishdi, aynan yarashdi. Video orqali o'lcham olishgani juda qulay bo'ldi.",
             "Платье икат сшили точно по мерке, село идеально. Очень удобно, что мерки сняли по видео.",
             "The ikat dress fits perfectly. Taking measurements by video was very convenient."),
            ("Aziz Y.", "O'g'lim uchun chopon va do'ppi to'plami buyurtma qildim. Sifati yaxshi, vaqtida yetkazib berishdi.",
             "Заказал для сына комплект чапан и тюбетейка. Качество хорошее, доставили вовремя.",
             "I ordered a chapan and skullcap set for my son. Good quality, delivered on time."),
            ("Sevara A.", "Atlas ko'ylakning rangi rasmdagidek chiqdi. Ustalar maslahat berib, fasonni ham tanlashga yordam berishdi.",
             "Цвет атласного платья совпал с фото. Мастера посоветовали и помогли выбрать фасон.",
             "The satin dress colour matched the photo. The tailors gave advice and helped choose the style."),
        ]
        for i, (name, uz, ru, en) in enumerate(data):
            Testimonial.objects.create(name=name, text_uz=uz, text_ru=ru, text_en=en, order=i)

    # -- bosh sahifa rasmi (faqat bo'sh bo'lsa)
    def _hero_image(self):
        hero = ContentBlock.objects.filter(key="hero").first()
        if hero and not hero.image:
            hero.image = ContentFile(product_image("bridal", "zardozi", "#7a1f35", 0), name="hero.jpg")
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
