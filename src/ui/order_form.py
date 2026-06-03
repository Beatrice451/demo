"""
Форма добавления/редактирования заказа
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QComboBox, QSpinBox, QMessageBox,
                             QFormLayout, QDateEdit, QTableWidget, QTableWidgetItem,
                             QHeaderView, QFrame)
from PyQt6.QtCore import Qt, QDate
from datetime import datetime, timedelta
import random


class OrderFormDialog(QDialog):
    """Диалоговое окно для добавления/редактирования заказа"""
    
    def __init__(self, db, parent=None, order_number=None):
        super().__init__(parent)
        self.db = db
        self.order_number = order_number  # None для добавления, номер для редактирования
        self.order = None
        self.order_items = []
        self.init_ui()
        self.load_data()
        
        if self.order_number:
            self.load_order()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        if self.order_number:
            self.setWindowTitle(f'Редактирование заказа #{self.order_number}')
        else:
            self.setWindowTitle('Добавление заказа')
        
        self.setMinimumSize(800, 600)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Форма основных данных заказа
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Артикул (только для редактирования)
        if self.order_number:
            self.order_number_label = QLabel(str(self.order_number))
            self.order_number_label.setStyleSheet('font-weight: bold;')
            form_layout.addRow('Номер заказа:', self.order_number_label)
        
        # Статус заказа
        self.status_combo = QComboBox()
        self.status_combo.setMinimumHeight(30)
        form_layout.addRow('Статус заказа*:', self.status_combo)
        
        # Адрес пункта выдачи
        self.pickup_point_combo = QComboBox()
        self.pickup_point_combo.setMinimumHeight(30)
        form_layout.addRow('Адрес пункта выдачи*:', self.pickup_point_combo)
        
        # Клиент
        self.client_combo = QComboBox()
        self.client_combo.setMinimumHeight(30)
        form_layout.addRow('Клиент*:', self.client_combo)
        
        # Дата заказа
        self.order_date_edit = QDateEdit()
        self.order_date_edit.setMinimumHeight(30)
        self.order_date_edit.setCalendarPopup(True)
        self.order_date_edit.setDate(QDate.currentDate())
        self.order_date_edit.dateChanged.connect(self.on_order_date_changed)
        form_layout.addRow('Дата заказа*:', self.order_date_edit)
        
        # Дата выдачи
        self.delivery_date_edit = QDateEdit()
        self.delivery_date_edit.setMinimumHeight(30)
        self.delivery_date_edit.setCalendarPopup(True)
        self.delivery_date_edit.setDate(QDate.currentDate().addDays(3))
        form_layout.addRow('Дата выдачи*:', self.delivery_date_edit)
        
        # Код получения
        self.pickup_code_spin = QSpinBox()
        self.pickup_code_spin.setMinimumHeight(30)
        self.pickup_code_spin.setRange(100, 999)
        self.pickup_code_spin.setValue(random.randint(100, 999))
        form_layout.addRow('Код получения*:', self.pickup_code_spin)
        
        layout.addLayout(form_layout)
        
        # Раздел: Состав заказа
        items_frame = QFrame()
        items_frame.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Sunken)
        items_layout = QVBoxLayout()
        
        items_header = QLabel('Состав заказа:')
        items_header.setStyleSheet('font-weight: bold; font-size: 14px;')
        items_layout.addWidget(items_header)
        
        # Управление составом заказа
        items_control_layout = QHBoxLayout()
        
        # Выбор товара
        self.product_combo = QComboBox()
        self.product_combo.setMinimumHeight(30)
        items_control_layout.addWidget(QLabel('Товар:'))
        items_control_layout.addWidget(self.product_combo, 1)
        
        # Количество
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setMinimumHeight(30)
        self.quantity_spin.setRange(1, 1000)
        self.quantity_spin.setValue(1)
        items_control_layout.addWidget(QLabel('Количество:'))
        items_control_layout.addWidget(self.quantity_spin)
        
        # Кнопка добавить товар
        add_item_btn = QPushButton('Добавить товар')
        add_item_btn.setMinimumHeight(30)
        add_item_btn.clicked.connect(self.add_item_to_order)
        items_control_layout.addWidget(add_item_btn)
        
        items_layout.addLayout(items_control_layout)
        
        # Таблица товаров в заказе
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(4)
        self.items_table.setHorizontalHeaderLabels(['Артикул', 'Название', 'Количество', 'Действие'])
        
        header = self.items_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        self.items_table.setMinimumHeight(200)
        items_layout.addWidget(self.items_table)
        
        items_frame.setLayout(items_layout)
        layout.addWidget(items_frame)
        
        # Кнопки управления
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('Сохранить')
        save_btn.setMinimumHeight(35)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        save_btn.clicked.connect(self.save_order)
        
        cancel_btn = QPushButton('Отмена')
        cancel_btn.setMinimumHeight(35)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-size: 14px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Загрузка справочных данных"""
        # Статусы заказов
        statuses = self.db.get_order_statuses()
        for status in statuses:
            self.status_combo.addItem(status['name'], status['id'])
        
        # Пункты выдачи
        pickup_points = self.db.get_pickup_points()
        for point in pickup_points:
            self.pickup_point_combo.addItem(point['address'], point['id'])
        
        # Клиенты
        clients = self.db.get_clients()
        for client in clients:
            self.client_combo.addItem(client['full_name'], client['id'])
        
        # Товары
        products = self.db.get_products()
        for product in products:
            self.product_combo.addItem(
                f"{product['article']} - {product['name']}", 
                product['article']
            )
    
    def load_order(self):
        """Загрузка данных заказа для редактирования"""
        self.order = self.db.get_order_by_number(self.order_number)
        
        if not self.order:
            QMessageBox.critical(self, 'Ошибка', 'Заказ не найден!')
            self.reject()
            return
        
        # Заполняем поля
        self.status_combo.setCurrentIndex(
            self.status_combo.findData(self.order['status_id'])
        )
        self.pickup_point_combo.setCurrentIndex(
            self.pickup_point_combo.findData(self.order['pickup_point_id'])
        )
        self.client_combo.setCurrentIndex(
            self.client_combo.findData(self.order['client_id'])
        )
        
        # Даты
        order_date = self.order['order_date']
        delivery_date = self.order['delivery_date']
        
        self.order_date_edit.setDate(QDate(order_date.year, order_date.month, order_date.day))
        self.delivery_date_edit.setDate(QDate(delivery_date.year, delivery_date.month, delivery_date.day))
        
        self.pickup_code_spin.setValue(self.order['pickup_code'])
        
        # Загружаем состав заказа
        self.order_items = self.db.get_order_items(self.order_number)
        self.refresh_items_table()
    
    def on_order_date_changed(self, date):
        """Обработчик изменения даты заказа"""
        # Дата выдачи должна быть >= дата заказа
        if self.delivery_date_edit.date() < date:
            self.delivery_date_edit.setDate(date.addDays(3))
        
        # Устанавливаем минимальную дату для выдачи
        self.delivery_date_edit.setMinimumDate(date)
    
    def add_item_to_order(self):
        """Добавление товара в состав заказа"""
        article = self.product_combo.currentData()
        quantity = self.quantity_spin.value()
        
        if not article:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите товар!')
            return
        
        # Проверяем, не добавлен ли уже этот товар
        for item in self.order_items:
            if item['article'] == article:
                QMessageBox.warning(
                    self, 
                    'Предупреждение', 
                    'Этот товар уже добавлен в заказ!\nИзмените количество в таблице.'
                )
                return
        
        # Получаем информацию о товаре
        product = self.db.get_product_by_article(article)
        if not product:
            QMessageBox.critical(self, 'Ошибка', 'Товар не найден!')
            return
        
        # Добавляем в список
        self.order_items.append({
            'article': article,
            'name': product['name'],
            'quantity': quantity,
            'price': product['price']
        })
        
        self.refresh_items_table()
    
    def remove_item_from_order(self, article):
        """Удаление товара из состава заказа"""
        self.order_items = [item for item in self.order_items if item['article'] != article]
        self.refresh_items_table()
    
    def refresh_items_table(self):
        """Обновление таблицы товаров в заказе"""
        self.items_table.setRowCount(len(self.order_items))
        
        for row, item in enumerate(self.order_items):
            # Артикул
            self.items_table.setItem(row, 0, QTableWidgetItem(item['article']))
            
            # Название
            self.items_table.setItem(row, 1, QTableWidgetItem(item['name']))
            
            # Количество
            self.items_table.setItem(row, 2, QTableWidgetItem(str(item['quantity'])))
            
            # Кнопка удаления
            remove_btn = QPushButton('Удалить')
            remove_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #da190b;
                }
            """)
            article = item['article']
            remove_btn.clicked.connect(lambda checked, a=article: self.remove_item_from_order(a))
            self.items_table.setCellWidget(row, 3, remove_btn)
    
    def validate_fields(self):
        """Валидация полей формы"""
        if self.status_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите статус заказа!')
            return False
        
        if self.pickup_point_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите пункт выдачи!')
            return False
        
        if self.client_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите клиента!')
            return False
        
        # Проверка дат
        order_date = self.order_date_edit.date()
        delivery_date = self.delivery_date_edit.date()
        
        if delivery_date < order_date:
            QMessageBox.warning(
                self, 
                'Ошибка', 
                'Дата выдачи не может быть раньше даты заказа!'
            )
            return False
        
        # Проверка состава заказа
        if not self.order_items:
            QMessageBox.warning(
                self, 
                'Ошибка', 
                'Добавьте хотя бы один товар в заказ!'
            )
            return False
        
        return True
    
    def save_order(self):
        """Сохранение заказа"""
        if not self.validate_fields():
            return
        
        # Собираем данные заказа
        order_date = self.order_date_edit.date()
        delivery_date = self.delivery_date_edit.date()
        
        order_data = {
            'status_id': self.status_combo.currentData(),
            'pickup_point_id': self.pickup_point_combo.currentData(),
            'client_id': self.client_combo.currentData(),
            'order_date': datetime(order_date.year(), order_date.month(), order_date.day()).date(),
            'delivery_date': datetime(delivery_date.year(), delivery_date.month(), delivery_date.day()).date(),
            'pickup_code': self.pickup_code_spin.value()
        }
        
        # Собираем состав заказа
        items = [{'article': item['article'], 'quantity': item['quantity']} 
                 for item in self.order_items]
        
        try:
            if self.order_number:
                # Редактирование
                success = self.db.update_order(self.order_number, order_data, items)
                if success:
                    QMessageBox.information(self, 'Успех', 'Заказ успешно обновлен!')
                    self.accept()
                else:
                    QMessageBox.critical(self, 'Ошибка', 'Не удалось обновить заказ!')
            else:
                # Добавление
                success = self.db.add_order(order_data, items)
                if success:
                    QMessageBox.information(self, 'Успех', 'Заказ успешно создан!')
                    self.accept()
                else:
                    QMessageBox.critical(self, 'Ошибка', 'Не удалось создать заказ!')
        
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Произошла ошибка:\n{str(e)}')
