import os
from io import BytesIO
from django.core.files.base import ContentFile
from django.db import models
from django.contrib.auth.models import User
from PIL import Image, ImageOps


def shrink_upload(f, max_side=1000, quality=80):
    """Yangi yuklangan rasmni kichraytiradi va WebP qiladi.
    Faqat yangi yuklangan fayl uchun ishlaydi; eski rasmlarga tegmaydi."""
    if not f or f._committed:
        return
    try:
        img = ImageOps.exif_transpose(Image.open(f))  # telefon rasmi aylanib qolmasligi uchun
    except Exception:
        return  # rasm emas: Django'ning o'z tekshiruvi xato beradi
    img.thumbnail((max_side, max_side))
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA" if "transparency" in img.info else "RGB")
    buf = BytesIO()
    img.save(buf, "WEBP", quality=quality, method=6)
    f.save(os.path.splitext(os.path.basename(f.name))[0] + ".webp", ContentFile(buf.getvalue()), save=False)

class Category(models.Model):
    name_uz = models.CharField(max_length=120); name_ru = models.CharField(max_length=120, blank=True); name_en = models.CharField(max_length=120, blank=True)
    slug = models.SlugField(unique=True)
    class Meta: verbose_name_plural = "Kategoriyalar"
    def __str__(self): return self.name_uz

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="products")
    name_uz = models.CharField(max_length=200); name_ru = models.CharField(max_length=200, blank=True); name_en = models.CharField(max_length=200, blank=True)
    description_uz = models.TextField(blank=True); description_ru = models.TextField(blank=True); description_en = models.TextField(blank=True)
    price = models.PositiveIntegerField(help_text="so'm (ming)"); old_price = models.PositiveIntegerField(null=True, blank=True)
    image = models.ImageField(upload_to="products/"); in_stock = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False); badge = models.CharField(max_length=30, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]; verbose_name_plural = "Mahsulotlar"
    def __str__(self): return self.name_uz
    def save(self, *a, **kw):
        shrink_upload(self.image)
        super().save(*a, **kw)

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")
    def __str__(self): return f"{self.product} — rasm"
    def save(self, *a, **kw):
        shrink_upload(self.image)
        super().save(*a, **kw)

class Order(models.Model):
    STATUS = [("new", "Yangi"), ("processing", "Jarayonda"), ("shipped", "Yuborildi"), ("done", "Yakunlandi"), ("cancelled", "Bekor qilindi")]
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=120); phone = models.CharField(max_length=30)
    address = models.TextField(); note = models.TextField(blank=True)
    total = models.PositiveIntegerField(default=0); status = models.CharField(max_length=12, choices=STATUS, default="new")
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]; verbose_name_plural = "Buyurtmalar"
    def __str__(self): return f"Buyurtma №{self.pk} — {self.name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, null=True, on_delete=models.SET_NULL)
    qty = models.PositiveIntegerField(default=1); price = models.PositiveIntegerField()

class Post(models.Model):
    title_uz = models.CharField(max_length=200); title_ru = models.CharField(max_length=200, blank=True); title_en = models.CharField(max_length=200, blank=True)
    body_uz = models.TextField(); body_ru = models.TextField(blank=True); body_en = models.TextField(blank=True)
    cover = models.ImageField(upload_to="blog/", blank=True); published = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]; verbose_name_plural = "Blog"
    def __str__(self): return self.title_uz
    def save(self, *a, **kw):
        shrink_upload(self.cover, max_side=1400)
        super().save(*a, **kw)

class ContactMessage(models.Model):
    name = models.CharField(max_length=120); phone = models.CharField(max_length=30, blank=True)
    message = models.TextField(); is_read = models.BooleanField(default=False); created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]; verbose_name_plural = "Xabarlar"
    def __str__(self): return f"{self.name} — {self.created:%d.%m.%Y}"

class SiteSettings(models.Model):
    """Bitta yozuv: sayt kontaktlari, ijtimoiy tarmoqlar, bosh sahifa matnlari."""
    phone = models.CharField(max_length=30, default="+998 90 000 00 00"); 
    address_uz = models.CharField(max_length=250, blank=True); address_ru = models.CharField(max_length=250, blank=True); address_en = models.CharField(max_length=250, blank=True)
    work_hours = models.CharField(max_length=120, default="Dushanba - Shanba: 9:00 - 18:00")
    instagram = models.URLField(blank=True); telegram = models.URLField(blank=True)
    hero_title_uz = models.CharField(max_length=120, default="Gulnoza Atelier"); hero_title_ru = models.CharField(max_length=120, blank=True); hero_title_en = models.CharField(max_length=120, blank=True)
    hero_sub_uz = models.CharField(max_length=250, blank=True); hero_sub_ru = models.CharField(max_length=250, blank=True); hero_sub_en = models.CharField(max_length=250, blank=True)
    brand_name = models.CharField(max_length=80, default="Gulnoza Atelier"); logo = models.ImageField(upload_to="site/", blank=True)
    whatsapp = models.CharField(max_length=30, blank=True)
    color_primary = models.CharField(max_length=7, default="#2438c9"); color_accent = models.CharField(max_length=7, default="#e8c547"); color_dark = models.CharField(max_length=7, default="#111a3a")
    footer_uz = models.CharField(max_length=250, blank=True); footer_ru = models.CharField(max_length=250, blank=True); footer_en = models.CharField(max_length=250, blank=True)
    meta_uz = models.CharField(max_length=250, blank=True); meta_ru = models.CharField(max_length=250, blank=True); meta_en = models.CharField(max_length=250, blank=True)
    show_stats = models.BooleanField(default=True)
    stat_products = models.PositiveIntegerField(default=500); stat_clients = models.PositiveIntegerField(default=1200); stat_masters = models.PositiveIntegerField(default=50)
    class Meta: verbose_name_plural = "Sayt sozlamalari"

    def __str__(self): return "Sayt sozlamalari"
    def save(self, *a, **kw):
        shrink_upload(self.logo, max_side=600)
        super().save(*a, **kw)

class MenuItem(models.Model):
    KEYS = [("home", "Bosh sahifa"), ("shop", "Katalog"), ("blog", "Blog"), ("contact", "Aloqa")]
    key = models.CharField(max_length=10, choices=KEYS, unique=True)
    label_uz = models.CharField(max_length=40); label_ru = models.CharField(max_length=40, blank=True); label_en = models.CharField(max_length=40, blank=True)
    order = models.PositiveSmallIntegerField(default=0); visible = models.BooleanField(default=True)
    class Meta: ordering = ["order"]
    def __str__(self): return self.label_uz

class ContentBlock(models.Model):
    KEYS = [("hero", "Bosh sahifa: asosiy qism"), ("about", "Biz haqimizda"), ("steps", "Buyurtma jarayoni sarlavhasi"), ("cta", "Pastki chaqiruv bloki")]
    key = models.CharField(max_length=10, choices=KEYS, unique=True)
    title_uz = models.CharField(max_length=200, blank=True); title_ru = models.CharField(max_length=200, blank=True); title_en = models.CharField(max_length=200, blank=True)
    text_uz = models.TextField(blank=True); text_ru = models.TextField(blank=True); text_en = models.TextField(blank=True)
    button_uz = models.CharField(max_length=60, blank=True); button_ru = models.CharField(max_length=60, blank=True); button_en = models.CharField(max_length=60, blank=True)
    button_link = models.CharField(max_length=120, blank=True, default="/shop"); image = models.ImageField(upload_to="site/", blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.get_key_display()
    def save(self, *a, **kw):
        shrink_upload(self.image, max_side=1200)
        super().save(*a, **kw)

class Step(models.Model):
    title_uz = models.CharField(max_length=80); title_ru = models.CharField(max_length=80, blank=True); title_en = models.CharField(max_length=80, blank=True)
    text_uz = models.TextField(); text_ru = models.TextField(blank=True); text_en = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    class Meta: ordering = ["order"]
    def __str__(self): return self.title_uz

class Testimonial(models.Model):
    name = models.CharField(max_length=80)
    text_uz = models.TextField(); text_ru = models.TextField(blank=True); text_en = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0); is_active = models.BooleanField(default=True)
    class Meta: ordering = ["order"]
    def __str__(self): return self.name

# ---- Admin uchun o'zbekcha nomlar ----
LANG = {"uz": "o'zbekcha", "ru": "ruscha", "en": "inglizcha"}
BASE = {"name": "Nomi", "description": "Tavsif", "title": "Sarlavha", "body": "Matn", "address": "Manzil", "hero_title": "Bosh sahifa sarlavhasi", "hero_sub": "Bosh sahifa matni",
        "text": "Matn", "button": "Tugma matni", "label": "Menyu nomi", "footer": "Sayt pastidagi matn", "meta": "Qidiruv tizimlari uchun tavsif"}
def uzify(m, one, many, **other):
    m._meta.verbose_name, m._meta.verbose_name_plural = one, many
    for f in m._meta.local_fields:
        n = f.name
        if n[-3:] in ("_uz", "_ru", "_en") and n[:-3] in BASE: f.verbose_name = f"{BASE[n[:-3]]} ({LANG[n[-2:]]})"
        elif n in other: f.verbose_name = other[n]
uzify(Category, "Kategoriya", "Kategoriyalar", slug="Havola nomi (lotincha, probelsiz)")
uzify(Product, "Mahsulot", "Mahsulotlar", category="Kategoriya", price="Narxi (ming so'mda)", old_price="Eski narxi (ming so'mda)", image="Asosiy rasm", in_stock="Mavjud", is_featured="Bosh sahifada ko'rsatish", badge="Belgi (masalan: Yangi)", created="Qo'shilgan vaqt")
uzify(ProductImage, "Qo'shimcha rasm", "Qo'shimcha rasmlar", product="Mahsulot", image="Rasm")
uzify(Order, "Buyurtma", "Buyurtmalar", user="Foydalanuvchi", name="Ism", phone="Telefon", address="Manzil", note="Izoh", total="Jami (ming so'm)", status="Holati", created="Vaqti")
uzify(OrderItem, "Buyurtma mahsuloti", "Buyurtma mahsulotlari", product="Mahsulot", qty="Soni", price="Narxi")
uzify(Post, "Maqola", "Blog maqolalari", cover="Muqova rasmi", published="E'lon qilingan", created="Vaqti")
uzify(ContactMessage, "Xabar", "Kelgan xabarlar", name="Ism", phone="Telefon", message="Xabar", is_read="O'qilgan", created="Vaqti")
uzify(SiteSettings, "Sayt sozlamalari", "Sayt sozlamalari", brand_name="Brend nomi", logo="Logotip", whatsapp="WhatsApp raqami", phone="Telefon", work_hours="Ish vaqti",
      instagram="Instagram havolasi", telegram="Telegram havolasi", color_primary="Asosiy rang (#2438c9)", color_accent="Qo'shimcha rang (#e8c547)", color_dark="To'q rang (#1d1b3f)",
      show_stats="Raqamlar blokini ko'rsatish", stat_products="Tikilgan libos soni", stat_clients="Mijozlar soni", stat_masters="Ustalar soni")
uzify(MenuItem, "Menyu bandi", "Pastki menyu", key="Sahifa", order="Tartib raqami", visible="Ko'rsatish")
uzify(ContentBlock, "Sayt bloki", "Sayt bloklari (matn va rasmlar)", key="Blok", button_link="Tugma havolasi (/shop, /contact)", image="Rasm", is_active="Ko'rsatish")
uzify(Step, "Jarayon bosqichi", "Buyurtma jarayoni bosqichlari", order="Tartib raqami")
uzify(Testimonial, "Mijoz fikri", "Mijozlar fikrlari", name="Mijoz ismi", order="Tartib raqami", is_active="Ko'rsatish")


# ---- Admin uchun tushuntirish matnlari (oddiy tilda, maydon tagida chiqadi) ----
def helpify(m, **texts):
    for f in m._meta.local_fields:
        if f.name in texts: f.help_text = texts[f.name]
helpify(Category, slug="Avtomatik to'ldiriladi. Faqat lotin harflari. Tegmang.")
helpify(Product,
        category="Mahsulot qaysi bo'limda turadi",
        name_uz="Masalan: Oltin atlas ko'ylak",
        description_uz="Qisqa yozing: mato, o'lchamlar, tikish muddati",
        price="MING so'mda yozing. Masalan: 195 deb yozsangiz, 195 000 so'm bo'ladi",
        old_price="Chegirma bo'lsa, oldingi (qimmat) narxni yozing, ham ming so'mda. Bo'lmasa bo'sh qoldiring",
        image="Eng chiroyli rasmni tanlang. Katta rasm bo'lsa ham mayli, o'zi kichrayadi",
        in_stock="Tugab qolsa, belgini oling. Saytda «Hozir mavjud emas» deb chiqadi",
        is_featured="Belgilansa, mahsulot bosh sahifada chiqadi",
        badge="Rasm ustidagi kichik yozuv. Masalan: YANGI yoki CHEGIRMA. Kerak bo'lmasa bo'sh qoldiring")
helpify(Order, status="Buyurtma qayerga yetganini shu yerda belgilang. Xaridor buni o'z sahifasida ko'radi",
        total="Mahsulotlar narxidan o'zi hisoblanadi (ming so'mda)")
helpify(Post, body_uz="Maqola matni. Abzaslar orasida bo'sh qator qoldiring", cover="Maqola tepasida chiqadigan rasm",
        published="Belgini olsangiz, maqola saytdan yashirinadi (o'chib ketmaydi)")
helpify(ContactMessage, is_read="Javob bergan bo'lsangiz, belgilab qo'ying")
helpify(SiteSettings,
        brand_name="Saytning tepasida va brauzer yorlig'ida chiqadi",
        logo="Kichik, fonsiz (PNG) rasm yaxshi. Bo'lmasa, faqat brend nomi chiqadi",
        phone="Masalan: +998 90 123 45 67", whatsapp="Masalan: +998901234567 (bo'sh joysiz)",
        instagram="To'liq havola. Masalan: https://instagram.com/gulnozaatelier", telegram="To'liq havola. Masalan: https://t.me/gulnozaatelier",
        work_hours="Masalan: Dushanba - Shanba: 9:00 - 18:00",
        color_primary="Tugmalar va asosiy yozuvlar rangi. Rangli katakni bosib tanlang",
        color_accent="Chiroyli chiziqlar va belgilar rangi", color_dark="To'q fon va ba'zi bloklar rangi",
        show_stats="Belgi olinsa, bosh sahifadagi 3 ta raqam yashiriladi",
        stat_products="Bosh sahifada chiqadigan raqam", stat_clients="Bosh sahifada chiqadigan raqam", stat_masters="Bosh sahifada chiqadigan raqam",
        meta_uz="Google qidiruvida chiqadigan 1-2 gap", footer_uz="Saytning eng pastida chiqadigan qisqa gap")
helpify(MenuItem, order="Kichik raqam oldinroq turadi (0, 1, 2, 3)", visible="Belgini olsangiz, menyuda ko'rinmaydi")
helpify(ContentBlock, button_link="Tugma bosilganda qaysi sahifa ochilishi: /shop (katalog) yoki /contact (aloqa)",
        image="Faqat «Bosh sahifa: asosiy qism» uchun. Bo'sh qolsa, birinchi mahsulot rasmi chiqadi",
        is_active="Belgini olsangiz, bu blok saytda ko'rinmaydi")
helpify(Step, order="Kichik raqam oldinroq turadi (0, 1, 2, 3)")
helpify(Testimonial, name="Masalan: Dilnoza K.", text_uz="Mijoz yozgan fikr", order="Kichik raqam oldinroq turadi")
