"""
Главный файл приложения
Система учета строительных материалов
Демо-экзамен 09.02.07, вариант В3, 2026 год
04.07.2026
"""

import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from pathlib import Path

from src.models.database import Database
from src.ui.login_window import LoginWindow
from src.ui.main_window import MainWindow


class Application:
    """Класс приложения"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        
        # Установка иконки приложения
        icon_path = Path(__file__).parent / 'resources' / '.task' / 'Модуль 1' / 'Прил_2_ОЗ_КОД 09.02.07-2-2026-М1' / 'import' / 'icon.ico'
        if icon_path.exists():
            self.app.setWindowIcon(QIcon(str(icon_path)))
        
        # Установка шрифта Calibri для всего приложения
        from PyQt6.QtGui import QFont
        font = QFont("Calibri", 10)
        self.app.setFont(font)
        
        self.db = Database()
        self.login_window = None
        self.main_window = None
        self.current_user = None
    
    def run(self):
        """Запуск приложения"""
        # Подключение к БД
        if not self.db.connect():
            QMessageBox.critical(None, 'Ошибка', 
                               'Не удалось подключиться к базе данных!\n'
                               'Проверьте, что MySQL запущен и доступен.')
            return 1
        
        # Показываем окно авторизации
        self.show_login_window()
        
        # Запуск событийного цикла
        result = self.app.exec()
        
        # Отключение от БД
        self.db.disconnect()
        
        return result
    
    def show_login_window(self):
        """Показать окно авторизации"""
        self.login_window = LoginWindow(self.db)
        self.login_window.login_success.connect(self.on_login_success)
        self.login_window.guest_login.connect(self.on_guest_login)
        self.login_window.show()
    
    def on_login_success(self, user):
        """Обработчик успешной авторизации"""
        self.current_user = user
        self.show_main_window()
    
    def on_guest_login(self):
        """Обработчик входа как гость"""
        self.current_user = None
        self.show_main_window()
    
    def show_main_window(self):
        """Показать главное окно"""
        self.main_window = MainWindow(self.db, self.current_user)
        self.main_window.show()
        
        # Когда главное окно закрывается, показываем окно авторизации
        self.main_window.destroyed.connect(self.show_login_window)


def main():
    """Точка входа"""
    app = Application()
    sys.exit(app.run())


if __name__ == '__main__':
    main()
