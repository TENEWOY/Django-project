                                *Сделано с ❤️ для тестового задания*(От Разумовского Вадима )
 Что умеет делать
- Показывать товары с красивыми страницами
-  Принимать платежи через Stripe
-  Группировать товары в заказы
-  Админка для управления товарами
-  Работает в Docker
-  Использует переменные окружения

Как запустить 

1. Склонируй репозиторий:
```bash
git clone <your-repo-url>
cd stripe_backend
```

2. Создать вирт окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
```
3. Поставить зависимости:
```bash
pip install -r requirements.txt
``

4. Настрой Stripe ключи в файле `.env`:
```env
STRIPE_PUBLIC_KEY=pk_test_твой_публичный_ключ
STRIPE_SECRET_KEY=sk_test_твой_секретный_ключ
```
5. Накати миграции и создай тестовые данные:
```bash
python manage.py migrate
python manage.py shell < create_superuser.py
python manage.py shell < create_test_data.py
```
6. Запускать сервер:
```bash
python manage.py runserver
```
- Админка: http://localhost:8000/admin/ 
  - Логин: `admin`
  - Пароль: `admin123`
  
- Страница товара: http://localhost:8000/item/8/ или http://localhost:8000/item/1/
- Заказ из нескольких товаров: http://localhost:8000/order/2/ или http://localhost:8000/order/3/

API эндпоинты

Структура проекта

```
stripe_backend/
├── payments/           # Основное приложение
│   ├── models.py      # Модели Item и Order
│   ├── views.py       # Логика страниц и API
│   ├── admin.py       # Настройки админки
│   └── urls.py        # URL маршруты
├── stripe_backend/     # Настройки Django
├── .env               # Переменные окружени
├── requirements.txt   # Зависимости Python
└── Dockerfile        # Для контейнеризации
```
                             
Доступные URL:

http://127.0.0.1:8000/ - главная

http://127.0.0.1:8000/Item/8/ - футболка

http://127.0.0.1:8000/Item/9/ - джинсы

http://127.0.0.1:8000/order/4/ - заказ

http://127.0.0.1:8000/admin/ - админка