from django import forms
from django.contrib import admin, messages
from django.contrib.auth.models import Group
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.html import format_html
from .models import *

# ---------- Umumiy yozuvlar ----------
admin.site.site_header = "Gulnoza Atelier — boshqaruv paneli"
admin.site.site_title = "Gulnoza Atelier"
admin.site.index_title = "Xush kelibsiz! Nimani o'zgartirmoqchisiz?"
admin.site.index_template = "admin/atelier_index.html"
admin.site.unregister(Group)  # «Guruhlar» kerak emas, chalg'itadi

_original_index = admin.site.index


def _index(request, extra_context=None):
    ctx = {
        "new_orders": Order.objects.filter(status="new").count(),
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
        "out_of_stock": Product.objects.filter(in_stock=False).count(),
        "products_total": Product.objects.count(),
        "orders_url": reverse("admin:api_order_changelist"),
        "messages_url": reverse("admin:api_contactmessage_changelist"),
        "products_url": reverse("admin:api_product_changelist"),
    }
    ctx.update(extra_context or {})
    return _original_index(request, ctx)


admin.site.index = _index


def thumb(image, size=60):
    if not image:
        return "—"
    return format_html('<img src="{}" style="height:{}px;width:auto;border-radius:6px">', image.url, size)


def langs(*names):
    """Har bir matn uchun uch tilni guruhlaydi. Ruscha va inglizcha yopiq turadi (ixtiyoriy)."""
    out = [("O'zbekcha", {"fields": [f"{n}_uz" for n in names]})]
    for title, l in (("Ruscha (ixtiyoriy)", "ru"), ("Inglizcha (ixtiyoriy)", "en")):
        out.append((title, {"fields": [f"{n}_{l}" for n in names], "classes": ["collapse"],
                            "description": "Bo'sh qoldirsangiz, saytda o'zbekcha matn ko'rinadi."}))
    return out


# ---------- Kategoriyalar ----------
@admin.register(Category)
class CatA(admin.ModelAdmin):
    list_display = ["name_uz", "product_count"]
    prepopulated_fields = {"slug": ("name_uz",)}
    fieldsets = langs("name") + [("Texnik (tegmang)", {"fields": ["slug"], "classes": ["collapse"]})]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_n=Count("products"))

    @admin.display(description="Mahsulotlar soni", ordering="_n")
    def product_count(self, obj): return obj._n


# ---------- Mahsulotlar ----------
class ImgInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ["image", "preview"]
    readonly_fields = ["preview"]
    verbose_name_plural = "Qo'shimcha rasmlar (ixtiyoriy)"

    @admin.display(description="Ko'rinishi")
    def preview(self, obj): return thumb(obj.image, 80) if obj.pk else "—"


@admin.register(Product)
class ProdA(admin.ModelAdmin):
    list_display = ["photo", "name_uz", "category", "price", "in_stock", "is_featured"]
    list_display_links = ["photo", "name_uz"]
    list_editable = ["price", "in_stock", "is_featured"]
    list_filter = ["category", "in_stock", "is_featured"]
    search_fields = ["name_uz", "name_ru", "name_en"]
    list_per_page = 20
    save_on_top = True
    inlines = [ImgInline]
    readonly_fields = ["main_preview"]
    fieldsets = [
        ("1. Asosiy ma'lumot", {"fields": ["name_uz", "category", "price", "old_price", "in_stock"]}),
        ("2. Rasm", {"fields": ["image", "main_preview"]}),
        ("3. Tavsif", {"fields": ["description_uz"]}),
        ("4. Saytda chiroyli ko'rsatish", {"fields": ["is_featured", "badge"]}),
        ("Boshqa tillar (ixtiyoriy — bo'sh qoldirsangiz, o'zbekcha ko'rinadi)",
         {"fields": ["name_ru", "name_en", "description_ru", "description_en"], "classes": ["collapse"]}),
    ]
    actions = ["mark_in", "mark_out", "show_home", "hide_home"]

    @admin.display(description="Rasm")
    def photo(self, obj): return thumb(obj.image)

    @admin.display(description="Hozirgi rasm")
    def main_preview(self, obj): return thumb(obj.image, 160) if obj.pk else "Saqlagandan keyin shu yerda ko'rinadi"

    @admin.action(description="Tanlanganlarni «Mavjud» qilish")
    def mark_in(self, request, qs): self.message_user(request, f"{qs.update(in_stock=True)} ta mahsulot sotuvga qaytdi.", messages.SUCCESS)

    @admin.action(description="Tanlanganlarni «Tugagan» qilish")
    def mark_out(self, request, qs): self.message_user(request, f"{qs.update(in_stock=False)} ta mahsulot «Tugagan» bo'ldi.", messages.SUCCESS)

    @admin.action(description="Tanlanganlarni bosh sahifada ko'rsatish")
    def show_home(self, request, qs): self.message_user(request, f"{qs.update(is_featured=True)} ta mahsulot bosh sahifaga chiqdi.", messages.SUCCESS)

    @admin.action(description="Tanlanganlarni bosh sahifadan olib tashlash")
    def hide_home(self, request, qs): self.message_user(request, f"{qs.update(is_featured=False)} ta mahsulot bosh sahifadan olindi.", messages.SUCCESS)


# ---------- Buyurtmalar ----------
class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ["product", "qty", "price"]
    readonly_fields = ["product", "qty", "price"]
    can_delete = False
    verbose_name_plural = "Buyurtma qilingan mahsulotlar"

    def has_add_permission(self, r, o=None): return False


@admin.register(Order)
class OrdA(admin.ModelAdmin):
    list_display = ["number", "name", "phone", "total", "status", "created"]
    list_display_links = ["number", "name"]
    list_editable = ["status"]
    list_filter = ["status"]
    search_fields = ["name", "phone"]
    date_hierarchy = "created"
    list_per_page = 25
    inlines = [ItemInline]
    readonly_fields = ["name", "phone", "address", "note", "user", "total", "created"]
    fieldsets = [
        ("Holati", {"fields": ["status"], "description": "Xaridorga qo'ng'iroq qilgach, holatni o'zgartiring."}),
        ("Xaridor", {"fields": ["name", "phone", "address", "note", "user"]}),
        ("Buyurtma", {"fields": ["total", "created"]}),
    ]
    actions = ["to_processing", "to_shipped", "to_done", "to_cancelled"]

    def has_add_permission(self, request): return False  # buyurtmani xaridor saytdan beradi

    @admin.display(description="№", ordering="id")
    def number(self, obj): return f"№{obj.pk}"

    def _set(self, request, qs, status, text):
        self.message_user(request, f"{qs.update(status=status)} ta buyurtma «{text}» holatiga o'tdi.", messages.SUCCESS)

    @admin.action(description="Holatini «Jarayonda» qilish")
    def to_processing(self, request, qs): self._set(request, qs, "processing", "Jarayonda")

    @admin.action(description="Holatini «Yuborildi» qilish")
    def to_shipped(self, request, qs): self._set(request, qs, "shipped", "Yuborildi")

    @admin.action(description="Holatini «Yakunlandi» qilish")
    def to_done(self, request, qs): self._set(request, qs, "done", "Yakunlandi")

    @admin.action(description="Holatini «Bekor qilindi» qilish")
    def to_cancelled(self, request, qs): self._set(request, qs, "cancelled", "Bekor qilindi")


# ---------- Blog ----------
@admin.register(Post)
class PostA(admin.ModelAdmin):
    list_display = ["cover_photo", "title_uz", "published", "created"]
    list_display_links = ["cover_photo", "title_uz"]
    list_editable = ["published"]
    search_fields = ["title_uz"]
    save_on_top = True
    fieldsets = [("Maqola", {"fields": ["title_uz", "body_uz", "cover", "published"]})] + langs("title", "body")[1:]

    @admin.display(description="Muqova")
    def cover_photo(self, obj): return thumb(obj.cover)


# ---------- Kelgan xabarlar ----------
@admin.register(ContactMessage)
class MsgA(admin.ModelAdmin):
    list_display = ["name", "phone", "short_text", "is_read", "created"]
    list_editable = ["is_read"]
    list_filter = ["is_read"]
    search_fields = ["name", "phone", "message"]
    readonly_fields = ["name", "phone", "message", "created"]
    fields = ["name", "phone", "message", "created", "is_read"]
    actions = ["mark_read", "mark_unread"]

    def has_add_permission(self, request): return False

    @admin.display(description="Xabar")
    def short_text(self, obj): return obj.message[:70] + ("…" if len(obj.message) > 70 else "")

    @admin.action(description="Tanlanganlarni «O'qilgan» qilish")
    def mark_read(self, request, qs): self.message_user(request, f"{qs.update(is_read=True)} ta xabar o'qilgan bo'ldi.", messages.SUCCESS)

    @admin.action(description="Tanlanganlarni «O'qilmagan» qilish")
    def mark_unread(self, request, qs): self.message_user(request, f"{qs.update(is_read=False)} ta xabar o'qilmagan bo'ldi.", messages.SUCCESS)


# ---------- Sayt sozlamalari (faqat bitta) ----------
class SetForm(forms.ModelForm):
    class Meta:
        model = SiteSettings; fields = "__all__"
        widgets = {f: forms.TextInput(attrs={"type": "color", "style": "width:70px;height:36px;padding:2px"}) for f in ("color_primary", "color_accent", "color_dark")}


@admin.register(SiteSettings)
class SetA(admin.ModelAdmin):
    form = SetForm
    save_on_top = True
    fieldsets = [("Brend", {"fields": ["brand_name", "logo"]}), ("Ranglar", {"fields": ["color_primary", "color_accent", "color_dark"]}),
                 ("Aloqa ma'lumotlari", {"fields": ["phone", "whatsapp", "work_hours", "address_uz"]}),
                 ("Ijtimoiy tarmoqlar", {"fields": ["instagram", "telegram"]}),
                 ("Saytning pastki matni va qidiruv tavsifi", {"fields": ["footer_uz", "meta_uz"]}),
                 ("Raqamlar bloki", {"fields": ["show_stats", "stat_products", "stat_clients", "stat_masters"]}),
                 ("Boshqa tillar (ixtiyoriy)", {"fields": ["address_ru", "address_en", "footer_ru", "footer_en", "meta_ru", "meta_en"], "classes": ["collapse"]})]

    def has_add_permission(self, request): return False
    def has_delete_permission(self, request, obj=None): return False

    def changelist_view(self, request, extra_context=None):
        # Ro'yxat kerak emas: to'g'ridan-to'g'ri tahrirlash oynasini ochamiz
        obj, _ = SiteSettings.objects.get_or_create(pk=1)
        return redirect(reverse("admin:api_sitesettings_change", args=[obj.pk]))


# ---------- Sayt kontenti: menyu, bloklar, bosqichlar, fikrlar ----------
@admin.register(MenuItem)
class MenuA(admin.ModelAdmin):
    list_display = ["label_uz", "key", "order", "visible"]
    list_editable = ["order", "visible"]
    list_display_links = ["label_uz"]
    fieldsets = [("Menyu bandi", {"fields": ["key", "order", "visible"]})] + langs("label")

    def has_add_permission(self, request): return MenuItem.objects.count() < len(MenuItem.KEYS)


@admin.register(ContentBlock)
class BlockA(admin.ModelAdmin):
    list_display = ["block_name", "title_uz", "is_active"]
    list_display_links = ["block_name", "title_uz"]
    list_editable = ["is_active"]
    fieldsets = [("Blok", {"fields": ["key", "is_active", "image", "button_link"]})] + langs("title", "text", "button")

    @admin.display(description="Blok")
    def block_name(self, obj): return obj.get_key_display()

    def has_add_permission(self, request): return ContentBlock.objects.count() < len(ContentBlock.KEYS)


@admin.register(Step)
class StepA(admin.ModelAdmin):
    list_display = ["order", "title_uz", "text_uz"]
    list_display_links = ["order", "title_uz"]
    fieldsets = [("Tartib", {"fields": ["order"]})] + langs("title", "text")


@admin.register(Testimonial)
class TestiA(admin.ModelAdmin):
    list_display = ["name", "short_text", "order", "is_active"]
    list_editable = ["order", "is_active"]
    list_display_links = ["name"]
    fieldsets = [("Mijoz", {"fields": ["name", "order", "is_active"]})] + langs("text")

    @admin.display(description="Fikr")
    def short_text(self, obj): return obj.text_uz[:70] + ("…" if len(obj.text_uz) > 70 else "")

# Foydalanuvchi = telefon raqam. Email hech qayerda ko'rinmaydi.
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
User._meta.get_field("username").verbose_name = "Telefon raqam"
class PhoneUserAdmin(UserAdmin):
    list_display = ["username", "first_name", "is_staff"]
    search_fields = ["username", "first_name"]
    fieldsets = [(None, {"fields": ["username", "password"]}), ("Shaxsiy", {"fields": ["first_name", "last_name"]}),
                 ("Huquqlar", {"fields": ["is_active", "is_staff", "is_superuser", "groups", "user_permissions"]})]
if admin.site.is_registered(User): admin.site.unregister(User)
admin.site.register(User, PhoneUserAdmin)
