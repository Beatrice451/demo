"""
Главное окно со списком товаров
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QScrollArea, QFrame, QLineEdit,
                             QComboBox, QMessageBox, QMenu)
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QPoint
from PyQt6.QtGui import QPixmap, QCursor
from pathlib import Path
from .product_form import ProductFormDialog
from .orders_window import OrdersWindow


class ProductCard(QFrame):
    """Виджет карточки товара"""
    
    edit_clicked = pyqtSignal(str)  # Сигнал для редактирования (артикул)
    delete_clicked = pyqtSignal(str)  # Сигнал для удаления (артикул)
    
    def __init__(self, product, is_admin=False):
        super().__init__()
        self.product = product
        self.is_admin = is_admin
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        
        # Устанавливаем курсор "палец" для кликабельных карточек
        if self.is_admin:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        self.init_ui()
    
    def mousePressEvent(self, event):
        """Обработка клика на карточку"""
        if event.button() == Qt.MouseButton.LeftButton and self.is_admin:
            self.edit_clicked.emit(self.product['article'])
        super().mousePressEvent(event)
    
    def show_context_menu(self, position):
        """Показать контекстное меню"""
        if not self.is_admin:
            return
        
        menu = QMenu(self)
        
        # Стиль меню с hover эффектом
        menu.setStyleSheet("""
            QMenu {
                background-color: white;
                border: 1px solid #999;
            }
            QMenu::item {
                padding: 5px 20px;
                background-color: white;
                color: black;
            }
            QMenu::item:selected {
                background-color: #0078d7;
                color: white;
            }
        """)
        
        edit_action = menu.addAction('Редактировать')
        delete_action = menu.addAction('Удалить')
        
        action = menu.exec(self.mapToGlobal(position))
        
        if action == edit_action:
            self.edit_clicked.emit(self.product['article'])
        elif action == delete_action:
            self.delete_clicked.emit(self.product['article'])
    
    def init_ui(self):
        """Инициализация интерфейса карточки"""
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        self.setLineWidth(1)
        
        # Определяем цвет фона в зависимости от остатка (без учета скидки)
        bg_color = 'white'
        if self.product['stock'] == 0:
            bg_color = '#ADD8E6'  # Голубой - нет на складе
        
        cursor_style = 'cursor: pointer;' if self.is_admin else ''
        
        self.setStyleSheet(f"""
            ProductCard {{
                background-color: {bg_color};
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                margin: 5px;
                color: #000000;
                {cursor_style}
            }}
            QLabel {{
                color: #000000;
            }}
        """)
        
        layout = QHBoxLayout()
        
        # Фото товара
        photo_label = QLabel()
        photo_label.setFixedSize(150, 100)
        photo_label.setScaledContents(True)
        
        photo_path = None
        if self.product['photo']:
            photo_path = Path(__file__).parent.parent.parent / 'resources' / 'images' / self.product['photo']
        
        if photo_path and photo_path.exists():
            pixmap = QPixmap(str(photo_path))
            photo_label.setPixmap(pixmap)
        else:
            # Заглушка
            placeholder_path = Path(__file__).parent.parent.parent / 'resources' / '.task' / 'Модуль 1' / 'Прил_2_ОЗ_КОД 09.02.07-2-2026-М1' / 'import' / 'picture.png'
            if placeholder_path.exists():
                pixmap = QPixmap(str(placeholder_path))
                photo_label.setPixmap(pixmap)
            else:
                photo_label.setText('Нет фото')
                photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                photo_label.setStyleSheet('background-color: #eee;')
        
        layout.addWidget(photo_label)
        
        # Информация о товаре
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        # Название
        name_label = QLabel(f"<b>{self.product['name']}</b>")
        name_label.setWordWrap(True)
        info_layout.addWidget(name_label)
        
        # Категория
        category_label = QLabel(f"Категория: {self.product['category']}")
        info_layout.addWidget(category_label)
        
        # Описание
        description_label = QLabel(f"Описание: {self.product['description']}")
        description_label.setWordWrap(True)
        info_layout.addWidget(description_label)
        
        # Производитель и поставщик
        manufacturer_label = QLabel(f"Производитель: {self.product['manufacturer']}")
        info_layout.addWidget(manufacturer_label)
        
        supplier_label = QLabel(f"Поставщик: {self.product['supplier']}")
        info_layout.addWidget(supplier_label)
        
        # Цена
        price_layout = QHBoxLayout()
        
        if self.product['discount'] > 0:
            # Старая цена (зачеркнутая красным)
            old_price = self.product['price']
            old_price_label = QLabel(f"<s style='color: red;'>{old_price:.2f} руб.</s>")
            price_layout.addWidget(old_price_label)
            
            # Новая цена
            new_price = old_price * (1 - self.product['discount'] / 100)
            new_price_label = QLabel(f"<b>{new_price:.2f} руб.</b>")
            price_layout.addWidget(new_price_label)
        else:
            price_label = QLabel(f"<b>{self.product['price']:.2f} руб.</b>")
            price_layout.addWidget(price_label)
        
        price_layout.addStretch()
        info_layout.addLayout(price_layout)
        
        # Единица измерения и остаток
        stock_label = QLabel(f"Остаток: {self.product['stock']} {self.product['unit']}")
        if self.product['stock'] == 0:
            stock_label.setStyleSheet('color: red; font-weight: bold;')
        info_layout.addWidget(stock_label)
        
        info_layout.addStretch()
        
        layout.addLayout(info_layout, 1)
        
        # Блок со скидкой (справа)
        # Цвет фона зависит от размера скидки
        discount_bg_color = '#F4A460' if self.product['discount'] > 12 else '#f0f0f0'
        
        discount_frame = QFrame()
        discount_frame.setFixedSize(120, 100)  # Ширина увеличена до 120px
        discount_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {discount_bg_color};
                border: 2px solid #ddd;
                border-radius: 5px;
            }}
        """)
        
        discount_layout = QVBoxLayout()
        discount_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        discount_title = QLabel('Действующая\nскидка')
        discount_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        discount_title.setStyleSheet('font-size: 12px; color: #666; font-weight: bold;')
        discount_title.setWordWrap(True)
        discount_layout.addWidget(discount_title)
        
        discount_value = QLabel(f"{self.product['discount']}%")
        discount_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if self.product['discount'] > 0:
            discount_value.setStyleSheet('font-size: 28px; font-weight: bold; color: #d32f2f;')
        else:
            discount_value.setStyleSheet('font-size: 28px; font-weight: bold; color: #999;')
        discount_layout.addWidget(discount_value)
        
        discount_frame.setLayout(discount_layout)
        layout.addWidget(discount_frame)
        
        self.setLayout(layout)


class MainWindow(QWidget):
    """Главное окно приложения"""
    
    def __init__(self, db, user=None):
        super().__init__()
        self.db = db
        self.user = user  # None для гостя
        self.products = []
        self.manufacturers = []
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle('Система учета строительных материалов')
        self.setMinimumSize(1000, 700)
        
        # Основной layout
        layout = QVBoxLayout()
        
        # Шапка
        header_layout = QHBoxLayout()
        
        # Логотип
        logo_path = Path(__file__).parent.parent.parent / 'resources' / '.task' / 'Модуль 1' / 'Прил_2_ОЗ_КОД 09.02.07-2-2026-М1' / 'import' / 'icon.png'
        if logo_path.exists():
            logo_label = QLabel()
            pixmap = QPixmap(str(logo_path))
            if not pixmap.isNull():
                logo_label.setPixmap(pixmap.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio))
                header_layout.addWidget(logo_label)
        
        # Заголовок
        title_label = QLabel('Система учета строительных материалов')
        title_label.setStyleSheet('font-size: 18px; font-weight: bold;')
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # ФИО пользователя
        if self.user:
            user_label = QLabel(self.user['full_name'])
            user_label.setStyleSheet('font-size: 14px; margin-right: 10px;')
            header_layout.addWidget(user_label)
        else:
            user_label = QLabel('Гость')
            user_label.setStyleSheet('font-size: 14px; margin-right: 10px;')
            header_layout.addWidget(user_label)
        
        # Кнопка выхода
        logout_btn = QPushButton('Выход')
        logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(logout_btn)
        
        layout.addLayout(header_layout)
        
        # Панель управления (поиск, фильтры, сортировка) - только для Менеджера и Администратора
        if self.user and self.user['role'] in ['Менеджер', 'Администратор']:
            control_layout = QHBoxLayout()
            
            # Поиск
            search_label = QLabel('Поиск:')
            self.search_input = QLineEdit()
            self.search_input.setPlaceholderText('Поиск по названию, категории, производителю, поставщику...')
            self.search_input.textChanged.connect(self.on_search_changed)
            
            control_layout.addWidget(search_label)
            control_layout.addWidget(self.search_input, 1)
            
            # Фильтр по производителю
            filter_label = QLabel('Производитель:')
            self.manufacturer_filter = QComboBox()
            self.manufacturer_filter.currentIndexChanged.connect(self.on_filter_changed)
            
            control_layout.addWidget(filter_label)
            control_layout.addWidget(self.manufacturer_filter)
            
            # Сортировка
            sort_label = QLabel('Сортировка:')
            self.sort_combo = QComboBox()
            self.sort_combo.addItem('По умолчанию', None)
            self.sort_combo.addItem('По остатку ↑', ('stock', 'ASC'))
            self.sort_combo.addItem('По остатку ↓', ('stock', 'DESC'))
            self.sort_combo.addItem('По цене ↑', ('price', 'ASC'))
            self.sort_combo.addItem('По цене ↓', ('price', 'DESC'))
            self.sort_combo.addItem('По скидке ↑', ('discount', 'ASC'))
            self.sort_combo.addItem('По скидке ↓', ('discount', 'DESC'))
            self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
            
            control_layout.addWidget(sort_label)
            control_layout.addWidget(self.sort_combo)
            
            layout.addLayout(control_layout)
        
        # Кнопки управления (только для Администратора)
        if self.user and self.user['role'] == 'Администратор':
            admin_layout = QHBoxLayout()
            
            add_product_btn = QPushButton('Добавить товар')
            add_product_btn.clicked.connect(self.add_product)
            admin_layout.addWidget(add_product_btn)
            
            orders_btn = QPushButton('Заказы')
            orders_btn.clicked.connect(self.show_orders)
            admin_layout.addWidget(orders_btn)
            
            admin_layout.addStretch()
            
            layout.addLayout(admin_layout)
        
        # Кнопка "Заказы" для Менеджера
        if self.user and self.user['role'] == 'Менеджер':
            manager_layout = QHBoxLayout()
            
            orders_btn = QPushButton('Заказы')
            orders_btn.clicked.connect(self.show_orders)
            manager_layout.addWidget(orders_btn)
            
            manager_layout.addStretch()
            
            layout.addLayout(manager_layout)
        
        # Область прокрутки для товаров
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.products_widget = QWidget()
        self.products_layout = QVBoxLayout()
        self.products_layout.setSpacing(5)
        self.products_widget.setLayout(self.products_layout)
        
        scroll_area.setWidget(self.products_widget)
        
        layout.addWidget(scroll_area)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Загрузка данных из БД"""
        # Загружаем производителей для фильтра
        if self.user and self.user['role'] in ['Менеджер', 'Администратор']:
            self.manufacturers = self.db.get_manufacturers()
            self.manufacturer_filter.clear()
            self.manufacturer_filter.addItem('Все производители', None)
            for manufacturer in self.manufacturers:
                self.manufacturer_filter.addItem(manufacturer['name'], manufacturer['id'])
        
        # Загружаем товары
        self.load_products()
    
    def load_products(self):
        """Загрузка товаров с учетом фильтров"""
        # Очищаем список
        while self.products_layout.count():
            child = self.products_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Параметры запроса
        search = None
        manufacturer_id = None
        sort_by = None
        sort_order = 'ASC'
        
        if self.user and self.user['role'] in ['Менеджер', 'Администратор']:
            search = self.search_input.text().strip() if self.search_input.text() else None
            manufacturer_id = self.manufacturer_filter.currentData()
            
            sort_data = self.sort_combo.currentData()
            if sort_data:
                sort_by, sort_order = sort_data
        
        # Получаем товары
        self.products = self.db.get_products(search, manufacturer_id, sort_by, sort_order)
        
        # Отображаем товары
        if not self.products:
            no_products_label = QLabel('Товары не найдены')
            no_products_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_products_label.setStyleSheet('font-size: 16px; color: #999; padding: 50px;')
            self.products_layout.addWidget(no_products_label)
        else:
            is_admin = self.user and self.user['role'] == 'Администратор'
            for product in self.products:
                card = ProductCard(product, is_admin)
                card.edit_clicked.connect(self.edit_product)
                card.delete_clicked.connect(self.delete_product)
                self.products_layout.addWidget(card)
        
        self.products_layout.addStretch()
    
    def on_search_changed(self):
        """Обработчик изменения поиска"""
        self.load_products()
    
    def on_filter_changed(self):
        """Обработчик изменения фильтра"""
        self.load_products()
    
    def on_sort_changed(self):
        """Обработчик изменения сортировки"""
        self.load_products()
    
    def add_product(self):
        """Добавление товара"""
        dialog = ProductFormDialog(self.db, self)
        if dialog.exec():
            self.load_products()
    
    def edit_product(self, article):
        """Редактирование товара"""
        dialog = ProductFormDialog(self.db, self, article)
        if dialog.exec():
            self.load_products()
    
    def delete_product(self, article):
        """Удаление товара"""
        reply = QMessageBox.question(
            self,
            'Подтверждение',
            f'Удалить товар {article}?\nЭто действие нельзя отменить.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self.db.delete_product(article)
            if success:
                QMessageBox.information(self, 'Успех', 'Товар успешно удален!')
                self.load_products()
            else:
                QMessageBox.warning(
                    self,
                    'Ошибка',
                    'Не удалось удалить товар!\nВозможно, товар используется в заказах.'
                )
    
    def show_orders(self):
        """Показать заказы"""
        self.orders_window = OrdersWindow(self.db, self.user)
        self.orders_window.show()
    
    def logout(self):
        """Выход"""
        self.close()
