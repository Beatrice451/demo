"""
Модуль для работы с базой данных
"""

import mysql.connector
from typing import Optional, List, Dict, Any


class Database:
    """Класс для работы с базой данных"""
    
    def __init__(self):
        self.connection = None
        self.config = {
            'host': 'localhost',
            'user': 'demo',
            'password': 'demo',
            'database': 'demo',
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci',
            'use_unicode': True
        }
    
    def connect(self):
        """Подключение к базе данных"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            return True
        except mysql.connector.Error as e:
            print(f"Ошибка подключения к БД: {e}")
            return False
    
    def disconnect(self):
        """Отключение от базы данных"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
    
    def execute_query(self, query: str, params: tuple = None) -> Optional[List[tuple]]:
        """Выполнение SELECT запроса"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            return result
        except mysql.connector.Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            return None
    
    def execute_update(self, query: str, params: tuple = None) -> bool:
        """Выполнение INSERT/UPDATE/DELETE запроса"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            cursor.close()
            return True
        except mysql.connector.Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            self.connection.rollback()
            return False
    
    # ========== Методы для работы с пользователями ==========
    
    def authenticate_user(self, login: str, password: str) -> Optional[Dict[str, Any]]:
        """Аутентификация пользователя"""
        query = """
            SELECT u.id, u.full_name, r.role_name
            FROM users u
            JOIN roles r ON u.role_id = r.id
            WHERE u.login = %s AND u.password = %s
        """
        result = self.execute_query(query, (login, password))
        if result and len(result) > 0:
            return {
                'id': result[0][0],
                'full_name': result[0][1],
                'role': result[0][2]
            }
        return None
    
    # ========== Методы для работы с товарами ==========
    
    def get_products(self, search: str = None, manufacturer_id: int = None, 
                     sort_by: str = None, sort_order: str = 'ASC') -> List[Dict[str, Any]]:
        """Получение списка товаров с фильтрацией и сортировкой"""
        query = """
            SELECT p.article, p.product_name, p.unit, p.price, p.discount, 
                   p.stock_quantity, p.description, p.photo,
                   c.category_name, m.manufacturer_name, s.supplier_name
            FROM products p
            JOIN categories c ON p.category_id = c.id
            JOIN manufacturers m ON p.manufacturer_id = m.id
            JOIN suppliers s ON p.supplier_id = s.id
            WHERE 1=1
        """
        params = []
        
        # Поиск
        if search:
            query += """ AND (p.product_name LIKE %s OR c.category_name LIKE %s 
                         OR m.manufacturer_name LIKE %s OR s.supplier_name LIKE %s)"""
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param, search_param])
        
        # Фильтрация по производителю
        if manufacturer_id:
            query += " AND p.manufacturer_id = %s"
            params.append(manufacturer_id)
        
        # Сортировка
        if sort_by:
            valid_columns = {
                'stock': 'p.stock_quantity',
                'price': 'p.price',
                'discount': 'p.discount'
            }
            if sort_by in valid_columns:
                order = 'ASC' if sort_order.upper() == 'ASC' else 'DESC'
                query += f" ORDER BY {valid_columns[sort_by]} {order}"
        
        result = self.execute_query(query, tuple(params) if params else None)
        
        products = []
        if result:
            for row in result:
                products.append({
                    'article': row[0],
                    'name': row[1],
                    'unit': row[2],
                    'price': float(row[3]),
                    'discount': row[4],
                    'stock': row[5],
                    'description': row[6],
                    'photo': row[7],
                    'category': row[8],
                    'manufacturer': row[9],
                    'supplier': row[10]
                })
        
        return products
    
    def get_product_by_article(self, article: str) -> Optional[Dict[str, Any]]:
        """Получение товара по артикулу"""
        query = """
            SELECT p.article, p.product_name, p.unit, p.price, p.discount, 
                   p.stock_quantity, p.description, p.photo,
                   p.category_id, p.manufacturer_id, p.supplier_id
            FROM products p
            WHERE p.article = %s
        """
        result = self.execute_query(query, (article,))
        
        if result and len(result) > 0:
            row = result[0]
            return {
                'article': row[0],
                'name': row[1],
                'unit': row[2],
                'price': float(row[3]),
                'discount': row[4],
                'stock': row[5],
                'description': row[6],
                'photo': row[7],
                'category_id': row[8],
                'manufacturer_id': row[9],
                'supplier_id': row[10]
            }
        return None
    
    def add_product(self, product: Dict[str, Any]) -> bool:
        """Добавление товара"""
        query = """
            INSERT INTO products (article, product_name, unit, price, supplier_id, 
                                manufacturer_id, category_id, discount, stock_quantity, 
                                description, photo)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            product['article'], product['name'], product['unit'], product['price'],
            product['supplier_id'], product['manufacturer_id'], product['category_id'],
            product['discount'], product['stock'], product['description'], product['photo']
        )
        return self.execute_update(query, params)
    
    def update_product(self, article: str, product: Dict[str, Any]) -> bool:
        """Обновление товара"""
        query = """
            UPDATE products
            SET product_name = %s, unit = %s, price = %s, supplier_id = %s,
                manufacturer_id = %s, category_id = %s, discount = %s, 
                stock_quantity = %s, description = %s, photo = %s
            WHERE article = %s
        """
        params = (
            product['name'], product['unit'], product['price'], product['supplier_id'],
            product['manufacturer_id'], product['category_id'], product['discount'],
            product['stock'], product['description'], product['photo'], article
        )
        return self.execute_update(query, params)
    
    def delete_product(self, article: str) -> bool:
        """Удаление товара"""
        # Проверяем, используется ли товар в заказах
        check_query = "SELECT COUNT(*) FROM order_items WHERE product_article = %s"
        result = self.execute_query(check_query, (article,))
        
        if result and result[0][0] > 0:
            return False  # Товар используется в заказах
        
        query = "DELETE FROM products WHERE article = %s"
        return self.execute_update(query, (article,))
    
    # ========== Методы для справочников ==========
    
    def get_categories(self) -> List[Dict[str, Any]]:
        """Получение списка категорий"""
        query = "SELECT id, category_name FROM categories ORDER BY category_name"
        result = self.execute_query(query)
        
        categories = []
        if result:
            for row in result:
                categories.append({'id': row[0], 'name': row[1]})
        
        return categories
    
    def get_manufacturers(self) -> List[Dict[str, Any]]:
        """Получение списка производителей"""
        query = "SELECT id, manufacturer_name FROM manufacturers ORDER BY manufacturer_name"
        result = self.execute_query(query)
        
        manufacturers = []
        if result:
            for row in result:
                manufacturers.append({'id': row[0], 'name': row[1]})
        
        return manufacturers
    
    def get_suppliers(self) -> List[Dict[str, Any]]:
        """Получение списка поставщиков"""
        query = "SELECT id, supplier_name FROM suppliers ORDER BY supplier_name"
        result = self.execute_query(query)
        
        suppliers = []
        if result:
            for row in result:
                suppliers.append({'id': row[0], 'name': row[1]})
        
        return suppliers
    
    # ========== Методы для работы с заказами ==========
    
    def get_orders(self) -> List[Dict[str, Any]]:
        """Получение списка заказов"""
        query = """
            SELECT o.order_number, o.order_date, o.delivery_date, 
                   pp.address, u.full_name, o.pickup_code, os.status_name
            FROM orders o
            JOIN pickup_points pp ON o.pickup_point_id = pp.id
            JOIN users u ON o.client_id = u.id
            JOIN order_statuses os ON o.status_id = os.id
            ORDER BY o.order_number DESC
        """
        result = self.execute_query(query)
        
        orders = []
        if result:
            for row in result:
                orders.append({
                    'order_number': row[0],
                    'order_date': row[1],
                    'delivery_date': row[2],
                    'address': row[3],
                    'client_name': row[4],
                    'pickup_code': row[5],
                    'status': row[6]
                })
        
        return orders
    
    def get_order_items(self, order_number: int) -> List[Dict[str, Any]]:
        """Получение состава заказа"""
        query = """
            SELECT oi.product_article, p.product_name, oi.quantity, p.price
            FROM order_items oi
            JOIN products p ON oi.product_article = p.article
            WHERE oi.order_id = %s
        """
        result = self.execute_query(query, (order_number,))
        
        items = []
        if result:
            for row in result:
                items.append({
                    'article': row[0],
                    'name': row[1],
                    'quantity': row[2],
                    'price': float(row[3])
                })
        
        return items
    
    def get_order_statuses(self) -> List[Dict[str, Any]]:
        """Получение списка статусов заказов"""
        query = "SELECT id, status_name FROM order_statuses"
        result = self.execute_query(query)
        
        statuses = []
        if result:
            for row in result:
                statuses.append({'id': row[0], 'name': row[1]})
        
        return statuses
    
    def get_pickup_points(self) -> List[Dict[str, Any]]:
        """Получение списка пунктов выдачи"""
        query = "SELECT id, address FROM pickup_points ORDER BY address"
        result = self.execute_query(query)
        
        points = []
        if result:
            for row in result:
                points.append({'id': row[0], 'address': row[1]})
        
        return points
    
    def get_order_by_number(self, order_number: int) -> Optional[Dict[str, Any]]:
        """Получение заказа по номеру"""
        query = """
            SELECT o.order_number, o.order_date, o.delivery_date, 
                   o.pickup_point_id, o.client_id, o.pickup_code, o.status_id
            FROM orders o
            WHERE o.order_number = %s
        """
        result = self.execute_query(query, (order_number,))
        
        if result and len(result) > 0:
            row = result[0]
            return {
                'order_number': row[0],
                'order_date': row[1],
                'delivery_date': row[2],
                'pickup_point_id': row[3],
                'client_id': row[4],
                'pickup_code': row[5],
                'status_id': row[6]
            }
        return None
    
    def get_clients(self) -> List[Dict[str, Any]]:
        """Получение списка клиентов (Авторизированный клиент)"""
        query = """
            SELECT u.id, u.full_name
            FROM users u
            JOIN roles r ON u.role_id = r.id
            WHERE r.role_name = 'Авторизированный клиент'
            ORDER BY u.full_name
        """
        result = self.execute_query(query)
        
        clients = []
        if result:
            for row in result:
                clients.append({'id': row[0], 'full_name': row[1]})
        
        return clients
    
    def add_order(self, order: Dict[str, Any], items: List[Dict[str, Any]]) -> bool:
        """Добавление заказа с товарами"""
        try:
            # Вставляем заказ
            query = """
                INSERT INTO orders (order_date, delivery_date, pickup_point_id, 
                                  client_id, pickup_code, status_id)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor = self.connection.cursor()
            cursor.execute(query, (
                order['order_date'], order['delivery_date'], order['pickup_point_id'],
                order['client_id'], order['pickup_code'], order['status_id']
            ))
            
            # Получаем ID нового заказа
            order_id = cursor.lastrowid
            
            # Вставляем товары в заказ
            items_query = """
                INSERT INTO order_items (order_id, product_article, quantity)
                VALUES (%s, %s, %s)
            """
            for item in items:
                cursor.execute(items_query, (order_id, item['article'], item['quantity']))
            
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ошибка добавления заказа: {e}")
            self.connection.rollback()
            return False
    
    def update_order(self, order_number: int, order: Dict[str, Any], items: List[Dict[str, Any]]) -> bool:
        """Обновление заказа и его товаров"""
        try:
            cursor = self.connection.cursor()
            
            # Обновляем заказ
            query = """
                UPDATE orders
                SET order_date = %s, delivery_date = %s, pickup_point_id = %s,
                    client_id = %s, pickup_code = %s, status_id = %s
                WHERE order_number = %s
            """
            cursor.execute(query, (
                order['order_date'], order['delivery_date'], order['pickup_point_id'],
                order['client_id'], order['pickup_code'], order['status_id'], order_number
            ))
            
            # Удаляем старые товары заказа
            cursor.execute("DELETE FROM order_items WHERE order_id = %s", (order_number,))
            
            # Вставляем новые товары
            items_query = """
                INSERT INTO order_items (order_id, product_article, quantity)
                VALUES (%s, %s, %s)
            """
            for item in items:
                cursor.execute(items_query, (order_number, item['article'], item['quantity']))
            
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ошибка обновления заказа: {e}")
            self.connection.rollback()
            return False
    
    def delete_order(self, order_number: int) -> bool:
        """Удаление заказа"""
        # Сначала удаляем состав заказа (каскадное удаление)
        query = "DELETE FROM orders WHERE order_number = %s"
        return self.execute_update(query, (order_number,))
