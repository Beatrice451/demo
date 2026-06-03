"""
Скрипт импорта данных из CSV файлов в базу данных MySQL
Демо-экзамен 09.02.07, вариант В3, 2026 год
"""

import csv
import mysql.connector
from pathlib import Path
from datetime import datetime
import shutil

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
IMAGES_SRC = BASE_DIR / 'resources' / '.task' / 'Модуль 1' / 'Прил_2_ОЗ_КОД 09.02.07-2-2026-М1' / 'import'
IMAGES_DEST = BASE_DIR / 'resources' / 'images'

def get_connection():
    """Создание подключения к БД"""
    return mysql.connector.connect(**DB_CONFIG)

def create_images_folder():
    """Создание папки для изображений"""
    IMAGES_DEST.mkdir(parents=True, exist_ok=True)
    print(f"[OK] Папка для изображений создана: {IMAGES_DEST}")

def copy_images():
    """Копирование изображений товаров"""
    image_files = list(IMAGES_SRC.glob('*.jpg')) + list(IMAGES_SRC.glob('*.jpeg')) + list(IMAGES_SRC.glob('*.png'))
    copied = 0
    for img in image_files:
        if img.name not in ['icon.jpg', 'icon.png']:  # Пропускаем иконки приложения
            dest_file = IMAGES_DEST / img.name
            if not dest_file.exists():
                shutil.copy2(img, dest_file)
                copied += 1
    print(f"[OK] Скопировано изображений: {copied}")

def import_users():
    """Импорт пользователей из user_import.csv"""
    conn = get_connection()
    cursor = conn.cursor()
    
    csv_file = CSV_DIR / 'user_import.csv'
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        count = 0
        for row in reader:
            # Пропускаем пустые строки
            if not row['Логин'].strip():
                continue
            
            role_name = row['Роль сотрудника'].strip()
            full_name = row['ФИО'].strip()
            login = row['Логин'].strip()
            password = row['Пароль'].strip()
            
            # Получаем ID роли
            cursor.execute("SELECT id FROM roles WHERE role_name = %s", (role_name,))
            role_result = cursor.fetchone()
            if not role_result:
                print(f"[WARNING] Роль '{role_name}' не найдена, пропускаем пользователя {login}")
                continue
            
            role_id = role_result[0]
            
            # Вставляем пользователя
            cursor.execute("""
                INSERT INTO users (role_id, full_name, login, password)
                VALUES (%s, %s, %s, %s)
            """, (role_id, full_name, login, password))
            count += 1
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"[OK] Импортировано пользователей: {count}")

def import_products():
    """Импорт товаров из Tovar.csv"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Сначала собираем уникальные значения для справочников
    categories = set()
    manufacturers = set()
    suppliers = set()
    
    csv_file = CSV_DIR / 'Tovar.csv'
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row['Артикул'].strip():
                continue
            categories.add(row['Категория товара'].strip())
            manufacturers.add(row['Производитель'].strip())
            suppliers.add(row['Поставщик'].strip())
    
    # Заполняем справочники
    for category in categories:
        cursor.execute("INSERT IGNORE INTO categories (category_name) VALUES (%s)", (category,))
    
    for manufacturer in manufacturers:
        cursor.execute("INSERT IGNORE INTO manufacturers (manufacturer_name) VALUES (%s)", (manufacturer,))
    
    for supplier in suppliers:
        cursor.execute("INSERT IGNORE INTO suppliers (supplier_name) VALUES (%s)", (supplier,))
    
    conn.commit()
    
    # Теперь импортируем товары
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        count = 0
        for row in reader:
            if not row['Артикул'].strip():
                continue
            
            article = row['Артикул'].strip()
            product_name = row['Наименование товара'].strip()
            unit = row['Единица измерения'].strip()
            price = float(row['Цена'])
            discount = int(row['Действующая скидка'])
            stock = int(row['Кол-во на складе'])
            description = row['Описание товара'].strip()
            photo = row['Фото'].strip() if row['Фото'].strip() else None
            
            # Получаем ID из справочников
            cursor.execute("SELECT id FROM categories WHERE category_name = %s", (row['Категория товара'].strip(),))
            category_id = cursor.fetchone()[0]
            
            cursor.execute("SELECT id FROM manufacturers WHERE manufacturer_name = %s", (row['Производитель'].strip(),))
            manufacturer_id = cursor.fetchone()[0]
            
            cursor.execute("SELECT id FROM suppliers WHERE supplier_name = %s", (row['Поставщик'].strip(),))
            supplier_id = cursor.fetchone()[0]
            
            # Вставляем товар
            cursor.execute("""
                INSERT INTO products (article, product_name, unit, price, supplier_id, 
                                    manufacturer_id, category_id, discount, stock_quantity, 
                                    description, photo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (article, product_name, unit, price, supplier_id, manufacturer_id, 
                  category_id, discount, stock, description, photo))
            count += 1
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"[OK] Импортировано товаров: {count}")

def import_pickup_points():
    """Импорт пунктов выдачи из Пункты выдачи_import.csv"""
    conn = get_connection()
    cursor = conn.cursor()
    
    csv_file = CSV_DIR / 'Пункты выдачи_import.csv'
    count = 0
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        for row in reader:
            if row and row[0].strip():
                address = row[0].strip()
                cursor.execute("INSERT INTO pickup_points (address) VALUES (%s)", (address,))
                count += 1
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"[OK] Импортировано пунктов выдачи: {count}")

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
    
    # Если не удалось распарсить, возвращаем текущую дату
    print(f"[WARNING] Не удалось распарсить дату: {date_str}, используем текущую")
    return datetime.now().date()

def import_orders():
    """Импорт заказов из Заказ_import.csv"""
    conn = get_connection()
    cursor = conn.cursor()
    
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
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"[OK] Импортировано заказов: {count}")

def main():
    """Главная функция импорта"""
    print("=" * 60)
    print("Импорт данных в базу данных")
    print("=" * 60)
    
    try:
        # Создаем папку для изображений и копируем файлы
        create_images_folder()
        copy_images()
        
        # Импортируем данные в правильном порядке (с учетом внешних ключей)
        print("\n--- Импорт пользователей ---")
        import_users()
        
        print("\n--- Импорт товаров ---")
        import_products()
        
        print("\n--- Импорт пунктов выдачи ---")
        import_pickup_points()
        
        print("\n--- Импорт заказов ---")
        import_orders()
        
        print("\n" + "=" * 60)
        print("[OK] Импорт данных завершен успешно!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[ERROR] Ошибка при импорте: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()

