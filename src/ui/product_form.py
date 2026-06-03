"""
Форма добавления/редактирования товара
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTextEdit, QComboBox,
                             QSpinBox, QDoubleSpinBox, QMessageBox, QFileDialog,
                             QFormLayout, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from pathlib import Path
from PIL import Image
import shutil


class ProductFormDialog(QDialog):
    """Диалоговое окно для добавления/редактирования товара"""
    
    def __init__(self, db, parent=None, article=None):
        super().__init__(parent)
        self.db = db
        self.article = article  # None для добавления, артикул для редактирования
        self.product = None
        self.photo_path = None
        self.init_ui()
        self.load_data()
        
        if self.article:
            self.load_product()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        if self.article:
            self.setWindowTitle('Редактирование товара')
        else:
            self.setWindowTitle('Добавление товара')
        
        self.setMinimumSize(600, 700)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Форма
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Артикул
        self.article_input = QLineEdit()
        self.article_input.setMinimumHeight(30)
        if self.article:
            self.article_input.setReadOnly(True)
            self.article_input.setStyleSheet('background-color: #f0f0f0;')
        form_layout.addRow('Артикул:', self.article_input)
        
        # Название
        self.name_input = QLineEdit()
        self.name_input.setMinimumHeight(30)
        form_layout.addRow('Название*:', self.name_input)
        
        # Категория
        self.category_combo = QComboBox()
        self.category_combo.setMinimumHeight(30)
        form_layout.addRow('Категория*:', self.category_combo)
        
        # Производитель
        self.manufacturer_combo = QComboBox()
        self.manufacturer_combo.setMinimumHeight(30)
        form_layout.addRow('Производитель*:', self.manufacturer_combo)
        
        # Поставщик
        self.supplier_combo = QComboBox()
        self.supplier_combo.setMinimumHeight(30)
        form_layout.addRow('Поставщик*:', self.supplier_combo)
        
        # Цена
        self.price_input = QDoubleSpinBox()
        self.price_input.setMinimumHeight(30)
        self.price_input.setRange(0, 1000000)
        self.price_input.setDecimals(2)
        self.price_input.setSuffix(' руб.')
        form_layout.addRow('Цена*:', self.price_input)
        
        # Единица измерения
        self.unit_input = QLineEdit()
        self.unit_input.setMinimumHeight(30)
        self.unit_input.setPlaceholderText('шт., м, кг и т.д.')
        form_layout.addRow('Единица измерения*:', self.unit_input)
        
        # Остаток на складе
        self.stock_input = QSpinBox()
        self.stock_input.setMinimumHeight(30)
        self.stock_input.setRange(0, 1000000)
        form_layout.addRow('Остаток на складе*:', self.stock_input)
        
        # Скидка
        self.discount_input = QSpinBox()
        self.discount_input.setMinimumHeight(30)
        self.discount_input.setRange(0, 100)
        self.discount_input.setSuffix(' %')
        form_layout.addRow('Скидка:', self.discount_input)
        
        layout.addLayout(form_layout)
        
        # Описание (отдельно, на всю ширину)
        desc_label = QLabel('Описание:')
        desc_label.setStyleSheet('font-weight: bold; margin-top: 10px;')
        layout.addWidget(desc_label)
        
        self.description_input = QTextEdit()
        self.description_input.setFixedHeight(100)
        self.description_input.setAcceptRichText(False)
        layout.addWidget(self.description_input)
        
        # Фото
        photo_frame = QFrame()
        photo_frame.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Sunken)
        photo_layout = QVBoxLayout()
        
        photo_label = QLabel('Фото товара:')
        photo_label.setStyleSheet('font-weight: bold;')
        photo_layout.addWidget(photo_label)
        
        # Превью фото
        self.photo_preview = QLabel()
        self.photo_preview.setFixedSize(300, 200)
        self.photo_preview.setScaledContents(False)
        self.photo_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_preview.setStyleSheet('border: 1px solid #ccc; background-color: #f9f9f9;')
        self.photo_preview.setText('Нет фото')
        photo_layout.addWidget(self.photo_preview)
        
        # Кнопки для фото
        photo_buttons_layout = QHBoxLayout()
        
        load_photo_btn = QPushButton('Загрузить фото')
        load_photo_btn.clicked.connect(self.load_photo)
        photo_buttons_layout.addWidget(load_photo_btn)
        
        remove_photo_btn = QPushButton('Удалить фото')
        remove_photo_btn.clicked.connect(self.remove_photo)
        photo_buttons_layout.addWidget(remove_photo_btn)
        
        photo_layout.addLayout(photo_buttons_layout)
        
        photo_info = QLabel('Рекомендуемый размер: 300x200 пикселей')
        photo_info.setStyleSheet('color: #666; font-size: 11px;')
        photo_layout.addWidget(photo_info)
        
        photo_frame.setLayout(photo_layout)
        layout.addWidget(photo_frame)
        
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
        save_btn.clicked.connect(self.save_product)
        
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
        # Категории
        categories = self.db.get_categories()
        for category in categories:
            self.category_combo.addItem(category['name'], category['id'])
        
        # Производители
        manufacturers = self.db.get_manufacturers()
        for manufacturer in manufacturers:
            self.manufacturer_combo.addItem(manufacturer['name'], manufacturer['id'])
        
        # Поставщики
        suppliers = self.db.get_suppliers()
        for supplier in suppliers:
            self.supplier_combo.addItem(supplier['name'], supplier['id'])
    
    def load_product(self):
        """Загрузка данных товара для редактирования"""
        self.product = self.db.get_product_by_article(self.article)
        
        if not self.product:
            QMessageBox.critical(self, 'Ошибка', 'Товар не найден!')
            self.reject()
            return
        
        # Заполняем поля
        self.article_input.setText(self.product['article'])
        self.name_input.setText(self.product['name'])
        self.description_input.setPlainText(self.product['description'])
        self.price_input.setValue(self.product['price'])
        self.unit_input.setText(self.product['unit'])
        self.stock_input.setValue(self.product['stock'])
        self.discount_input.setValue(self.product['discount'])
        
        # Устанавливаем выбранные значения в комбобоксах
        self.category_combo.setCurrentIndex(
            self.category_combo.findData(self.product['category_id'])
        )
        self.manufacturer_combo.setCurrentIndex(
            self.manufacturer_combo.findData(self.product['manufacturer_id'])
        )
        self.supplier_combo.setCurrentIndex(
            self.supplier_combo.findData(self.product['supplier_id'])
        )
        
        # Загружаем фото
        if self.product['photo']:
            self.photo_path = self.product['photo']
            self.display_photo()
    
    def display_photo(self):
        """Отображение фото в превью"""
        if not self.photo_path:
            self.photo_preview.clear()
            self.photo_preview.setText('Нет фото')
            return
        
        photo_full_path = Path(__file__).parent.parent.parent / 'resources' / 'images' / self.photo_path
        
        if photo_full_path.exists():
            pixmap = QPixmap(str(photo_full_path))
            if not pixmap.isNull():
                self.photo_preview.setPixmap(
                    pixmap.scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio)
                )
            else:
                self.photo_preview.setText('Ошибка загрузки фото')
        else:
            self.photo_preview.setText('Файл не найден')
    
    def load_photo(self):
        """Загрузка фото"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            'Выберите фото товара',
            '',
            'Изображения (*.png *.jpg *.jpeg)'
        )
        
        if not file_path:
            return
        
        try:
            # Открываем изображение
            img = Image.open(file_path)
            width, height = img.size
            
            # Проверяем размер
            if width > 300 or height > 200:
                reply = QMessageBox.question(
                    self,
                    'Изменить размер?',
                    f'Размер изображения {width}x{height} превышает рекомендуемый 300x200.\n'
                    'Изменить размер автоматически?',
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.Yes:
                    # Изменяем размер с сохранением пропорций
                    img.thumbnail((300, 200), Image.Resampling.LANCZOS)
                else:
                    QMessageBox.warning(
                        self,
                        'Предупреждение',
                        'Изображение будет использовано в исходном размере.\n'
                        'Это может повлиять на отображение в интерфейсе.'
                    )
            
            # Генерируем имя файла
            original_name = Path(file_path).name
            extension = Path(file_path).suffix
            
            # Для нового товара генерируем временное имя
            if not self.article:
                new_filename = f"temp_{original_name}"
            else:
                new_filename = f"{self.article}{extension}"
            
            # Сохраняем в папку images
            images_dir = Path(__file__).parent.parent.parent / 'resources' / 'images'
            images_dir.mkdir(parents=True, exist_ok=True)
            
            new_path = images_dir / new_filename
            img.save(new_path)
            
            # Удаляем старое фото если было
            if self.photo_path and self.article:
                old_path = images_dir / self.photo_path
                if old_path.exists() and old_path != new_path:
                    old_path.unlink()
            
            self.photo_path = new_filename
            self.display_photo()
            
            QMessageBox.information(self, 'Успех', 'Фото успешно загружено!')
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось загрузить фото:\n{str(e)}')
    
    def remove_photo(self):
        """Удаление фото"""
        if not self.photo_path:
            QMessageBox.information(self, 'Информация', 'Фото отсутствует')
            return
        
        reply = QMessageBox.question(
            self,
            'Подтверждение',
            'Удалить фото товара?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.photo_path = None
            self.display_photo()
    
    def validate_fields(self):
        """Валидация полей формы"""
        if not self.article_input.text().strip():
            QMessageBox.warning(self, 'Ошибка', 'Введите артикул!')
            self.article_input.setFocus()
            return False
        
        if not self.name_input.text().strip():
            QMessageBox.warning(self, 'Ошибка', 'Введите название товара!')
            self.name_input.setFocus()
            return False
        
        if self.category_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите категорию!')
            return False
        
        if self.manufacturer_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите производителя!')
            return False
        
        if self.supplier_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите поставщика!')
            return False
        
        if self.price_input.value() <= 0:
            QMessageBox.warning(self, 'Ошибка', 'Укажите корректную цену!')
            self.price_input.setFocus()
            return False
        
        if not self.unit_input.text().strip():
            QMessageBox.warning(self, 'Ошибка', 'Введите единицу измерения!')
            self.unit_input.setFocus()
            return False
        
        return True
    
    def save_product(self):
        """Сохранение товара"""
        if not self.validate_fields():
            return
        
        # Собираем данные
        product_data = {
            'article': self.article_input.text().strip(),
            'name': self.name_input.text().strip(),
            'unit': self.unit_input.text().strip(),
            'price': self.price_input.value(),
            'supplier_id': self.supplier_combo.currentData(),
            'manufacturer_id': self.manufacturer_combo.currentData(),
            'category_id': self.category_combo.currentData(),
            'discount': self.discount_input.value(),
            'stock': self.stock_input.value(),
            'description': self.description_input.toPlainText().strip(),
            'photo': self.photo_path
        }
        
        try:
            if self.article:
                # Редактирование
                success = self.db.update_product(self.article, product_data)
                if success:
                    QMessageBox.information(self, 'Успех', 'Товар успешно обновлен!')
                    self.accept()
                else:
                    QMessageBox.critical(self, 'Ошибка', 'Не удалось обновить товар!')
            else:
                # Добавление
                # Переименовываем временное фото если было
                if self.photo_path and self.photo_path.startswith('temp_'):
                    images_dir = Path(__file__).parent.parent.parent / 'resources' / 'images'
                    old_path = images_dir / self.photo_path
                    extension = Path(self.photo_path).suffix
                    new_filename = f"{product_data['article']}{extension}"
                    new_path = images_dir / new_filename
                    
                    if old_path.exists():
                        shutil.move(str(old_path), str(new_path))
                        product_data['photo'] = new_filename
                
                success = self.db.add_product(product_data)
                if success:
                    QMessageBox.information(self, 'Успех', 'Товар успешно добавлен!')
                    self.accept()
                else:
                    QMessageBox.critical(self, 'Ошибка', 'Не удалось добавить товар!\nВозможно, артикул уже существует.')
        
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Произошла ошибка:\n{str(e)}')
