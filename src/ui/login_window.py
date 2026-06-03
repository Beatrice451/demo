"""
Окно авторизации
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from pathlib import Path


class LoginWindow(QWidget):
    """Окно авторизации"""
    
    login_success = pyqtSignal(dict)  # Сигнал успешной авторизации
    guest_login = pyqtSignal()  # Сигнал входа как гость
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle('Авторизация - Система учета строительных материалов')
        self.setFixedSize(450, 500)
        
        # Основной layout
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(15)
        
        # Логотип
        logo_path = Path(__file__).parent.parent.parent / 'resources' / '.task' / 'Модуль 1' / 'Прил_2_ОЗ_КОД 09.02.07-2-2026-М1' / 'import' / 'icon.png'
        if logo_path.exists():
            logo_label = QLabel()
            pixmap = QPixmap(str(logo_path))
            if not pixmap.isNull():
                logo_label.setPixmap(pixmap.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio))
                logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(logo_label)
        
        # Заголовок
        title_label = QLabel('Система учета\nстроительных материалов')
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet('font-size: 16px; font-weight: bold; margin: 10px;')
        layout.addWidget(title_label)
        
        # Форма входа
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)
        
        # Логин
        login_label = QLabel('Логин:')
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText('Введите логин')
        self.login_input.setMinimumHeight(35)
        
        # Пароль
        password_label = QLabel('Пароль:')
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Введите пароль')
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(35)
        self.password_input.returnPressed.connect(self.login)
        
        form_layout.addWidget(login_label)
        form_layout.addWidget(self.login_input)
        form_layout.addSpacing(10)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_input)
        
        layout.addLayout(form_layout)
        
        layout.addSpacing(20)
        
        # Кнопки
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(15)
        
        # Кнопка "Войти"
        login_btn = QPushButton('Войти')
        login_btn.setMinimumHeight(40)
        login_btn.setStyleSheet("""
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
        login_btn.clicked.connect(self.login)
        
        # Кнопка "Войти как гость"
        guest_btn = QPushButton('Войти как гость')
        guest_btn.setMinimumHeight(40)
        guest_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-size: 14px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        guest_btn.clicked.connect(self.login_as_guest)
        
        buttons_layout.addWidget(login_btn)
        buttons_layout.addWidget(guest_btn)
        
        layout.addLayout(buttons_layout)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def login(self):
        """Вход по логину и паролю"""
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()
        
        if not login or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля!')
            return
        
        # Аутентификация
        user = self.db.authenticate_user(login, password)
        
        if user:
            self.login_success.emit(user)
            self.close()
        else:
            QMessageBox.critical(self, 'Ошибка', 'Неверный логин или пароль!')
            self.password_input.clear()
            self.password_input.setFocus()
    
    def login_as_guest(self):
        """Вход как гость"""
        self.guest_login.emit()
        self.close()
