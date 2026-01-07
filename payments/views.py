from django.shortcuts import render, get_object_or_404
import stripe
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from .models import Item, Order

# Настраиваем Stripe API ключ
stripe.api_key = settings.STRIPE_SECRET_KEY

def buy_item(request, id):
    """
    Получаем Stripe Session ID для оплаты товара
    Это API метод, который вызывается через JavaScript
    """
    item = get_object_or_404(Item, id=id)
    
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price_data": {
                    "currency": "rub",  # Меняем на рубли
                    "product_data": {
                        "name": item.name,
                        "description": item.description,
                    },
                    "unit_amount": item.price, 
                },
                "quantity": 1,
            }],
            mode="payment",
            success_url=request.build_absolute_uri("/success/"),  
            cancel_url=request.build_absolute_uri(f"/item/{item.id}/"),
        )
        return JsonResponse({"id": session.id})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

def item_page(request, id):
    """
    Страница товара с кнопкой покупки
    Здесь можно было бы сделать шаблон, но для простоты оставлю HTML в коде
    """
    item = get_object_or_404(Item, id=id)
    
    stripe_public_key = settings.STRIPE_PUBLIC_KEY
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Купить {item.name}</title>
        <meta charset="utf-8">
        <script src="https://js.stripe.com/v3/"></script>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            .product {{ max-width: 500px; }}
            .price {{ font-size: 24px; color: #2e7d32; font-weight: bold; }}
            .buy-btn {{ 
                background: #6772e5; 
                color: white; 
                padding: 12px 24px; 
                border: none; 
                border-radius: 4px; 
                font-size: 16px; 
                cursor: pointer;
            }}
            .buy-btn:hover {{ background: #5469d4; }}
        </style>
    </head>
    <body>
        <div class="product">
            <h1>{item.name}</h1>
            <p>{item.description}</p>
            <div class="price">{item.price / 100:.0f} ₽</div>
            <br>
            <button id="buy-button" class="buy-btn">Купить</button>
        </div>

        <script>
            // Инициализируем Stripe
            const stripe = Stripe('{stripe_public_key}');
            
            document.getElementById('buy-button').addEventListener('click', function() {{
                // Показываем пользователю, что что-то происходит
                this.disabled = true;
                this.textContent = 'Обрабатываем...';
                
                // Отправляем запрос на создание сессии
                fetch('/buy/{item.id}/', {{
                    method: 'GET',
                    headers: {{
                        'X-Requested-With': 'XMLHttpRequest',
                    }}
                }})
                .then(response => response.json())
                .then(data => {{
                    if (data.error) {{
                        alert('Ошибка: ' + data.error);
                        this.disabled = false;
                        this.textContent = 'Купить';
                    }} else {{
                        // Перенаправляем на Stripe Checkout
                        stripe.redirectToCheckout({{ sessionId: data.id }});
                    }}
                }})
                .catch(error => {{
                    console.error('Ошибка:', error);
                    alert('Произошла ошибка. Попробуйте еще раз.');
                    this.disabled = false;
                    this.textContent = 'Купить';
                }});
            }});
        </script>
    </body>
    </html>
    """
    
    return HttpResponse(html_content)

def buy_order(request, id):
    """
    Оплата целого заказа (несколько товаров)
    """
    order = get_object_or_404(Order, id=id)
    
    # Собираем все товары из заказа
    line_items = []
    for item in order.items.all():
        line_items.append({
            "price_data": {
                "currency": "rub",
                "product_data": {
                    "name": item.name,
                    "description": item.description,
                },
                "unit_amount": item.price,
            },
            "quantity": 1,
        })
    
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=line_items,
            mode="payment",
            success_url=request.build_absolute_uri("/success/"),
            cancel_url=request.build_absolute_uri(f"/order/{order.id}/"),
        )
        return JsonResponse({"id": session.id})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

def order_page(request, id):
    """
    Страница заказа с несколькими товарами
    """
    order = get_object_or_404(Order, id=id)
    
    items_html = ""
    for item in order.items.all():
        items_html += f"<li>{item.name} — {item.price / 100:.0f} ₽</li>"
    
    stripe_public_key = settings.STRIPE_PUBLIC_KEY
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Заказ №{order.id}</title>
        <meta charset="utf-8">
        <script src="https://js.stripe.com/v3/"></script>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            .order {{ max-width: 600px; }}
            .total {{ font-size: 20px; font-weight: bold; color: #2e7d32; }}
            .pay-btn {{ 
                background: #6772e5; 
                color: white; 
                padding: 12px 24px; 
                border: none; 
                border-radius: 4px; 
                font-size: 16px; 
                cursor: pointer;
            }}
            .pay-btn:hover {{ background: #5469d4; }}
            ul {{ list-style-type: none; padding: 0; }}
            li {{ padding: 8px; border-bottom: 1px solid #eee; }}
        </style>
    </head>
    <body>
        <div class="order">
            <h1>Заказ №{order.id}</h1>
            <h3>Товары:</h3>
            <ul>{items_html}</ul>
            <div class="total">Итого: {order.total_amount() / 100:.0f} ₽</div>
            <br>
            <button id="pay-button" class="pay-btn">Оплатить заказ</button>
        </div>

        <script>
            const stripe = Stripe('{stripe_public_key}');
            
            document.getElementById('pay-button').addEventListener('click', function() {{
                this.disabled = true;
                this.textContent = 'Обрабатываем...';
                
                fetch('/buy/order/{order.id}/', {{
                    method: 'GET',
                    headers: {{
                        'X-Requested-With': 'XMLHttpRequest',
                    }}
                }})
                .then(response => response.json())
                .then(data => {{
                    if (data.error) {{
                        alert('Ошибка: ' + data.error);
                        this.disabled = false;
                        this.textContent = 'Оплатить заказ';
                    }} else {{
                        stripe.redirectToCheckout({{ sessionId: data.id }});
                    }}
                }})
                .catch(error => {{
                    console.error('Ошибка:', error);
                    alert('Произошла ошибка. Попробуйте еще раз.');
                    this.disabled = false;
                    this.textContent = 'Оплатить заказ';
                }});
            }});
        </script>
    </body>
    </html>
    """
    
    return HttpResponse(html_content)

def home_page(request):
    """Главная страница с списком всех товаров"""
    items = Item.objects.all()
    
    items_html = ""
    for item in items:
        items_html += f"""
        <div class="item-card">
            <h3>{item.name}</h3>
            <p>{item.description}</p>
            <div class="price">{item.price / 100:.0f} ₽</div>
            <a href="/item/{item.id}/" class="btn">Посмотреть</a>
        </div>
        """
    
    return HttpResponse(f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Интернет-магазин</title>
        <meta charset="utf-8">
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
            .container {{ max-width: 1200px; margin: 0 auto; }}
            h1 {{ text-align: center; color: #333; }}
            .items-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-top: 30px; }}
            .item-card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .price {{ font-size: 20px; color: #2e7d32; font-weight: bold; margin: 10px 0; }}
            .btn {{ 
                display: inline-block;
                background: #6772e5; 
                color: white; 
                padding: 10px 20px; 
                text-decoration: none;
                border-radius: 4px; 
                font-size: 14px;
            }}
            .btn:hover {{ background: #5469d4; }}
            .admin-link {{ text-align: center; margin-top: 30px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🛍️ Интернет-магазин</h1>
            <div class="items-grid">
                {items_html}
            </div>
            <div class="admin-link">
                <a href="/admin/" class="btn">Админка</a>
            </div>
        </div>
    </body>
    </html>
    """)

def success_page(request):
    """Страница успешной оплаты"""
    return HttpResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Оплата прошла успешно!</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; text-align: center; margin-top: 100px; }
            .success { color: #2e7d32; }
            .btn { 
                display: inline-block;
                background: #6772e5; 
                color: white; 
                padding: 10px 20px; 
                text-decoration: none;
                border-radius: 4px; 
                margin-top: 20px;
            }
        </style>
    </head>
    <body>
        <div class="success">
            <h1>✓ Оплата прошла успешно!</h1>
            <p>Спасибо за покупку!</p>
            <a href="/" class="btn">Вернуться к покупкам</a>
        </div>
    </body>
    </html>
    """)

def cancel_page(request):
    """Страница отмены оплаты"""
    return HttpResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Оплата отменена</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; text-align: center; margin-top: 100px; }
            .cancel { color: #d32f2f; }
            .btn { 
                display: inline-block;
                background: #6772e5; 
                color: white; 
                padding: 10px 20px; 
                text-decoration: none;
                border-radius: 4px; 
                margin-top: 20px;
            }
        </style>
    </head>
    <body>
        <div class="cancel">
            <h1>Оплата отменена</h1>
            <p>Вы можете попробовать еще раз.</p>
            <a href="/" class="btn">Вернуться к покупкам</a>
        </div>
    </body>
    </html>
    """)