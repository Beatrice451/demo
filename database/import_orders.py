"""
Скрипт импорта только заказов
"""

import csv
import mysql.connector
from pathlib import Path
from datetime import datetime

# Конфигурация подключения к БД
DB_CONFIG = {
    'host': 'localhost',
    'user': 'demo',
    'password': 'demo',
    'database': 'demo',
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci',
    'use_unicode': True
}

# Пути к файлам
BASE_DIR = Path(__file__).parent.parent
CSV_DIR = BASE_DIR / 'resources' / '.task' / 'Модуль 1' / 'Прил_2_ОЗ_КОД 09.02.07-2-2026-М1' / 'import' / 'csv'

def get_connection():
    """Создание подключения к БД"""
    return mysql.connector.connect(**DB_CONFIG)

def parse_order_items(items_str):
    """Парсинг строки с артикулами и количеством: 'PMEZMH, 2, BPV4MM, 2' -> [(PMEZMH, 2), (BPV4MM, 2)]"""
    items = []
    parts = [p.strip() for p in items_str.split(',')]
    
    # Парсим пары: артикул, количество
    for i in range(0, len(parts), 2):
        if i + 1 < len(parts):
            article = parts[i]
            try:
                quantity = int(parts[i + 1])
                items.append((article, quantity))
            except ValueError:
                continue
    
    return items

def parse_date(date_str):
    """Парсинг даты в различных форматах"""
    date_str = date_str.strip()
    
    # Пробуем разные форматы
    formats = ['%m/%d/%Y', '%d.%m.%Y', '%Y-%m-%d']
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    
    # Если не удалось распарсить, возвращаем None
    return None

def import_orders():
    """Импорт заказов из Заказ_import.csv"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Очищаем таблицы заказов
    cursor.execute("DELETE FROM order_items")
    cursor.execute("DELETE FROM orders")
    
    csv_file = CSV_DIR / 'Заказ_import.csv'
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        count = 0
        for row in reader:
            if not row['Номер заказа'].strip():
                continue
            
            order_number = int(row['Номер заказа'])
            articles_str = row['Артикул заказа'].strip()
            order_date = parse_date(row['Дата заказа'])
            delivery_date = parse_date(row['Дата доставки'])
            
            # Пропускаем заказы с невалидными датами
            if order_date is None or delivery_date is None:
                print(f"[WARNING] Невалидные даты в заказе {order_number}, пропускаем")
                continue
            
            # Проверяем constraint
            if delivery_date < order_date:
                print(f"[WARNING] Дата доставки раньше даты заказа в заказе {order_number}, пропускаем")
                continue
            
            pickup_point_index = int(row['Адрес пункта выдачи'])
            client_name = row['ФИО авторизированного клиента'].strip()
            pickup_code = int(row['Код для получения'])
            status_name = row['Статус заказа'].strip()
            
            # Получаем ID статуса
            cursor.execute("SELECT id FROM order_statuses WHERE status_name = %s", (status_name,))
            status_result = cursor.fetchone()
            if not status_result:
                print(f"[WARNING] Статус '{status_name}' не найден, пропускаем заказ {order_number}")
                continue
            status_id = status_result[0]
            
            # Получаем ID пункта выдачи (по индексу из CSV, который начинается с 1)
            cursor.execute("SELECT id FROM pickup_points ORDER BY id LIMIT 1 OFFSET %s", (pickup_point_index - 1,))
            pickup_result = cursor.fetchone()
            if not pickup_result:
                print(f"[WARNING] Пункт выдачи #{pickup_point_index} не найден, пропускаем заказ {order_number}")
                continue
            pickup_point_id = pickup_result[0]
            
            # Получаем ID клиента по ФИО
            cursor.execute("SELECT id FROM users WHERE full_name = %s", (client_name,))
            client_result = cursor.fetchone()
            if not client_result:
                print(f"[WARNING] Клиент '{client_name}' не найден, пропускаем заказ {order_number}")
                continue
            client_id = client_result[0]
            
            # Вставляем заказ
            cursor.execute("""
                INSERT INTO orders (order_number, order_date, delivery_date, pickup_point_id, 
                                  client_id, pickup_code, status_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (order_number, order_date, delivery_date, pickup_point_id, client_id, pickup_code, status_id))
            
            # Парсим и вставляем состав заказа
            order_items = parse_order_items(articles_str)
            for article, quantity in order_items:
                # Проверяем существование товара
                cursor.execute("SELECT article FROM products WHERE article = %s", (article,))
                if cursor.fetchone():
                    cursor.execute("""
                        INSERT INTO order_items (order_id, product_article, quantity)
                        VALUES (%s, %s, %s)
                    """, (order_number, article, quantity))
                else:
                    print(f"[WARNING] Товар {article} не найден для заказа {order_number}")
            
            count += 1
            print(f"[OK] Импортирован заказ #{order_number}")
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"\n[OK] Всего импортировано заказов: {count}")

if __name__ == '__main__':
    print("=" * 60)
    print("Импорт заказов")
    print("=" * 60)
    import_orders()
    print("=" * 60)
