import re
from django.contrib.auth.models import User
from rest_framework import serializers
from .models import *

# O'zbekiston operator va shahar kodlari (+998 XX ...)
UZ_CODES = {"20", "33", "50", "55", "61", "62", "65", "66", "67", "69", "70", "71", "72", "73", "74", "75", "76",
            "77", "78", "79", "88", "90", "91", "93", "94", "95", "97", "98", "99"}
PHONE_ERR = "Telefon raqam noto'g'ri. Masalan: +998 90 123 45 67"


def clean_phone(v):
    """Raqamni tekshiradi va '+998 90 123 45 67' ko'rinishiga keltiradi. Noto'g'ri bo'lsa xato beradi."""
    v = (v or "").strip()
    if not re.fullmatch(r"[\d\s+\-()]+", v):  # harf va boshqa belgilar mumkin emas
        raise serializers.ValidationError(PHONE_ERR)
    d = re.sub(r"\D", "", v)
    if len(d) > 9 and d.startswith("998"):
        d = d[3:]
    if len(d) != 9 or d[:2] not in UZ_CODES:
        raise serializers.ValidationError(PHONE_ERR)
    return f"+998 {d[:2]} {d[2:5]} {d[5:7]} {d[7:]}"


class TR(serializers.ModelSerializer):
    tr = []
    def to_representation(self, o):
        d = super().to_representation(o); lang = self.context["request"].GET.get("lang", "uz")
        for f in self.tr:
            uz = d.pop(f + "_uz", ""); ru = d.pop(f + "_ru", ""); en = d.pop(f + "_en", "")
            d[f] = {"uz": uz, "ru": ru, "en": en}.get(lang) or uz
        return d

class CategorySer(TR):
    tr = ["name"]
    class Meta: model = Category; fields = "__all__"
class ProductSer(TR):
    tr = ["name", "description"]
    category_slug = serializers.CharField(source="category.slug", read_only=True)
    images = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = "__all__"

    def get_images(self, obj):
        request = self.context["request"]
        return [request.build_absolute_uri(i.image.url) for i in obj.images.all()]
class PostSer(TR):
    tr = ["title", "body"]
    class Meta: model = Post; fields = "__all__"
class SettingsSer(TR):
    tr = ["address", "footer", "meta"]
    class Meta: model = SiteSettings; exclude = ["hero_title_uz","hero_title_ru","hero_title_en","hero_sub_uz","hero_sub_ru","hero_sub_en"]
class ContactSer(serializers.ModelSerializer):
    class Meta: model = ContactMessage; fields = ["name", "phone", "message"]; extra_kwargs = {"phone": {"required": True, "allow_blank": False}}
    def validate_phone(self, v):
        return clean_phone(v)
class ItemSer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(in_stock=True)); qty = serializers.IntegerField(min_value=1)
class OrderSer(serializers.ModelSerializer):
    items = ItemSer(many=True, write_only=True, allow_empty=False)
    lines = serializers.SerializerMethodField()  # buyurtma tarkibi (tarix sahifasi uchun)
    class Meta:
        model = Order
        fields = ["id", "name", "phone", "address", "note", "items", "lines", "total", "status", "created"]
        read_only_fields = ["total", "status", "created"]
        extra_kwargs = {"phone": {"error_messages": {"required": "Telefon raqamni kiriting.", "blank": "Telefon raqamni kiriting."}}}
    def validate_phone(self, v): return clean_phone(v)
    def get_lines(self, o):
        request = self.context["request"]; lang = request.GET.get("lang", "uz"); out = []
        for i in o.items.all():
            p = i.product
            out.append({"product": p.id if p else None,
                        "name": ((getattr(p, f"name_{lang}", "") or p.name_uz) if p else "—"),
                        "image": request.build_absolute_uri(p.image.url) if p and p.image else "",
                        "qty": i.qty, "price": i.price})
        return out
    def create(self, v):
        items = v.pop("items"); user = self.context["request"].user
        o = Order.objects.create(user=self.context["request"].user, **v); t = 0
        for i in items:
            OrderItem.objects.create(order=o, product=i["product"], qty=i["qty"], price=i["product"].price); t += i["product"].price * i["qty"]
        o.total = t; o.save(); return o
class RegisterSer(serializers.Serializer):
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=60)
    phone = serializers.CharField(write_only=True, error_messages={"required": "Telefon raqamni kiriting.", "blank": "Telefon raqamni kiriting."})
    password = serializers.CharField(write_only=True, min_length=6, error_messages={"min_length": "Parol kamida 6 ta belgidan iborat bo'lishi kerak."})

    def validate_phone(self, v):
        v = clean_phone(v).replace(" ", "")
        if User.objects.filter(username=v).exists():
            raise serializers.ValidationError("Bu raqam ro'yxatdan o'tgan. Kirish bo'limiga o'ting.")
        return v

    def create(self, v):
        return User.objects.create_user(username=v["phone"], password=v["password"], first_name=v.get("first_name", ""))

class MenuSer(TR):
    tr = ["label"]
    class Meta: model = MenuItem; fields = "__all__"
class BlockSer(TR):
    tr = ["title", "text", "button"]
    class Meta: model = ContentBlock; fields = "__all__"
class StepSer(TR):
    tr = ["title", "text"]
    class Meta: model = Step; fields = "__all__"
class TestiSer(TR):
    tr = ["text"]
    class Meta: model = Testimonial; fields = "__all__"
