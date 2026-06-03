"""
Окно для работы с заказами
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QDialog, QTextEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from .order_form import OrderFormDialog


class OrderDetailsDialog(QDialog):
    """Диалог с деталями заказа"""
    
    def __init__(self, db, order_number, parent=None):
        super().__init__(parent)
        self.db = db
        self.order_number = order_number
        self.init_ui()
        self.load_order_items()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle(f'Состав заказа #{self.order_number}')
        self.setMinimumSize(600, 400)
        
        layout = QVBoxLayout()
        
        # Таблица товаров
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(4)
        self.items_table.setHorizontalHeaderLabels(['Артикул', 'Название', 'Количество', 'Цена'])
        
        header = self.items_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.items_table)
        
        # Итого
        self.total_label = QLabel()
        self.total_label.setStyleSheet('font-size: 14px; font-weight: bold; padding: 10px;')
        layout.addWidget(self.total_label)
        
        # Кнопка закрытия
        close_btn = QPushButton('Закрыть')
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
    
    def load_order_items(self):
        """Загрузка состава заказа"""
        items = self.db.get_order_items(self.order_number)
        
        self.items_table.setRowCount(len(items))
        
        total = 0
        for row, item in enumerate(items):
            self.items_table.setItem(row, 0, QTableWidgetItem(item['article']))
            self.items_table.setItem(row, 1, QTableWidgetItem(item['name']))
            self.items_table.setItem(row, 2, QTableWidgetItem(str(item['quantity'])))
            
            price_item = QTableWidgetItem(f"{item['price']:.2f} руб.")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.items_table.setItem(row, 3, price_item)
            
            total += item['price'] * item['quantity']
        
        self.total_label.setText(f"Итого: {total:.2f} руб.")


class OrdersWindow(QWidget):
    """Окно со списком заказов"""
    
    def __init__(self, db, user):
        super().__init__()
        self.db = db
        self.user = user
        self.orders = []
        self.setWindowModality(Qt.WindowModality.ApplicationModal)  # Модальное окно
        self.init_ui()
        self.load_orders()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle('Заказы')
        self.setMinimumSize(1000, 600)
        
        layout = QVBoxLayout()
        
        # Заголовок
        header_layout = QHBoxLayout()
        
        title_label = QLabel('Список заказов')
        title_label.setStyleSheet('font-size: 18px; font-weight: bold;')
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Кнопка "Назад"
        back_btn = QPushButton('Назад')
        back_btn.clicked.connect(self.close)
        header_layout.addWidget(back_btn)
        
        layout.addLayout(header_layout)
        
        # Кнопки управления (только для Администратора)
        if self.user and self.user['role'] == 'Администратор':
            admin_layout = QHBoxLayout()
            
            add_order_btn = QPushButton('Добавить заказ')
            add_order_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    padding: 8px 15px;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
            """)
            add_order_btn.clicked.connect(self.add_order)
            admin_layout.addWidget(add_order_btn)
            
            edit_order_btn = QPushButton('Редактировать заказ')
            edit_order_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    padding: 8px 15px;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #0b7dda;
                }
            """)
            edit_order_btn.clicked.connect(self.edit_order)
            admin_layout.addWidget(edit_order_btn)
            
            delete_btn = QPushButton('Удалить заказ')
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    padding: 8px 15px;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #da190b;
                }
            """)
            delete_btn.clicked.connect(self.delete_order)
            admin_layout.addWidget(delete_btn)
            
            admin_layout.addStretch()
            
            layout.addLayout(admin_layout)
        
        # Таблица заказов
        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(7)
        self.orders_table.setHorizontalHeaderLabels([
            '№ заказа', 'Дата заказа', 'Дата доставки', 
            'Адрес', 'Клиент', 'Код', 'Статус'
        ])
        
        # Настройка столбцов
        header = self.orders_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        
        # Включаем сортировку
        self.orders_table.setSortingEnabled(True)
        
        # Выделение всей строки
        self.orders_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.orders_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        # Двойной клик для просмотра деталей
        self.orders_table.cellDoubleClicked.connect(self.show_order_details)
        
        layout.addWidget(self.orders_table)
        
        # Информация
        info_label = QLabel('Двойной клик по заказу для просмотра состава')
        info_label.setStyleSheet('color: #666; font-size: 11px; padding: 5px;')
        layout.addWidget(info_label)
        
        self.setLayout(layout)
    
    def load_orders(self):
        """Загрузка заказов"""
        self.orders = self.db.get_orders()
        
        self.orders_table.setRowCount(len(self.orders))
        self.orders_table.setSortingEnabled(False)  # Отключаем на время заполнения
        
        for row, order in enumerate(self.orders):
            # Номер заказа
            order_num_item = QTableWidgetItem()
            order_num_item.setData(Qt.ItemDataRole.DisplayRole, order['order_number'])
            self.orders_table.setItem(row, 0, order_num_item)
            
            # Дата заказа
            self.orders_table.setItem(row, 1, QTableWidgetItem(str(order['order_date'])))
            
            # Дата доставки
            self.orders_table.setItem(row, 2, QTableWidgetItem(str(order['delivery_date'])))
            
            # Адрес
            self.orders_table.setItem(row, 3, QTableWidgetItem(order['address']))
            
            # Клиент
            self.orders_table.setItem(row, 4, QTableWidgetItem(order['client_name']))
            
            # Код
            code_item = QTableWidgetItem()
            code_item.setData(Qt.ItemDataRole.DisplayRole, order['pickup_code'])
            self.orders_table.setItem(row, 5, code_item)
            
            # Статус
            status_item = QTableWidgetItem(order['status'])
            if order['status'] == 'Новый':
                status_item.setBackground(Qt.GlobalColor.yellow)
                status_item.setForeground(Qt.GlobalColor.black)
            elif order['status'] == 'Завершен':
                status_item.setBackground(Qt.GlobalColor.lightGray)
                status_item.setForeground(Qt.GlobalColor.black)
            self.orders_table.setItem(row, 6, status_item)
        
        self.orders_table.setSortingEnabled(True)  # Включаем обратно
    
    def show_order_details(self, row, column):
        """Показать детали заказа"""
        order_number = int(self.orders_table.item(row, 0).text())
        
        dialog = OrderDetailsDialog(self.db, order_number, self)
        dialog.exec()
    
    def add_order(self):
        """Добавление заказа"""
        dialog = OrderFormDialog(self.db, self)
        if dialog.exec():
            self.load_orders()
    
    def edit_order(self):
        """Редактирование заказа"""
        selected_rows = self.orders_table.selectedItems()
        
        if not selected_rows:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите заказ для редактирования!')
            return
        
        row = self.orders_table.currentRow()
        order_number = int(self.orders_table.item(row, 0).text())
        
        dialog = OrderFormDialog(self.db, self, order_number)
        if dialog.exec():
            self.load_orders()
    
    def delete_order(self):
        """Удаление заказа"""
        selected_rows = self.orders_table.selectedItems()
        
        if not selected_rows:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите заказ для удаления!')
            return
        
        row = self.orders_table.currentRow()
        order_number = int(self.orders_table.item(row, 0).text())
        
        reply = QMessageBox.question(
            self,
            'Подтверждение',
            f'Удалить заказ #{order_number}?\nЭто действие нельзя отменить.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self.db.delete_order(order_number)
            if success:
                QMessageBox.information(self, 'Успех', 'Заказ успешно удален!')
                self.load_orders()
            else:
                QMessageBox.critical(self, 'Ошибка', 'Не удалось удалить заказ!')
