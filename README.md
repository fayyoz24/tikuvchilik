# Atelier do'koni (React + Django REST)
Kirish va ro'yxatdan o'tish faqat telefon raqam + parol bilan.

    cd backend
    pip install -r requirements.txt
    # backend/.env faylida: SECRET_KEY=uzun-maxfiy-matn va DEBUG=1
    python manage.py yangi_baza --yes   # yangi baza + demo ma'lumotlar (qayta yozilsa, eskisini o'chiradi)
    python manage.py createsuperuser      # Telefon raqam: +998901234567 (bo'sh joysiz)
    python manage.py runserver

    cd frontend && npm install && npm run dev

Arxivda tayyor db.sqlite3 bor: u bilan yangi_baza shart emas, faqat createsuperuser va runserver.
Deploydan oldin `config/settings.py` dagi ALLOWED_HOSTS, CORS manzillari va `VITE_API` ni yangi domenga moslang.
