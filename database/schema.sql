-- =====================================================
-- База данных: Система учета строительных материалов
-- Демо-экзамен 09.02.07, вариант В3, 2026 год
-- =====================================================

DROP
DATABASE IF EXISTS demo;
CREATE
DATABASE demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE
demo;

-- =====================================================
-- Справочные таблицы
-- =====================================================

-- Таблица: Роли
CREATE TABLE roles
(
    id        INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE,
    INDEX     idx_role_name (role_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Категории товаров
CREATE TABLE categories
(
    id            INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    INDEX         idx_category_name (category_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Производители
CREATE TABLE manufacturers
(
    id                INT AUTO_INCREMENT PRIMARY KEY,
    manufacturer_name VARCHAR(100) NOT NULL UNIQUE,
    INDEX             idx_manufacturer_name (manufacturer_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Поставщики
CREATE TABLE suppliers
(
    id            INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL UNIQUE,
    INDEX         idx_supplier_name (supplier_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Статусы заказов
CREATE TABLE order_statuses
(
    id          INT AUTO_INCREMENT PRIMARY KEY,
    status_name VARCHAR(50) NOT NULL UNIQUE,
    INDEX       idx_status_name (status_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- Основные таблицы
-- =====================================================

-- Таблица: Пользователи
CREATE TABLE users
(
    id        INT AUTO_INCREMENT PRIMARY KEY,
    role_id   INT          NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    login     VARCHAR(100) NOT NULL UNIQUE,
    password  VARCHAR(100) NOT NULL,
    FOREIGN KEY (role_id) REFERENCES roles (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX     idx_login (login),
    INDEX     idx_role_id (role_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Товары
CREATE TABLE products
(
    article         VARCHAR(20) PRIMARY KEY,
    product_name    VARCHAR(255)   NOT NULL,
    unit            VARCHAR(20)    NOT NULL,
    price           DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
    supplier_id     INT            NOT NULL,
    manufacturer_id INT            NOT NULL,
    category_id     INT            NOT NULL,
    discount        INT          DEFAULT 0 CHECK (discount >= 0 AND discount <= 100),
    stock_quantity  INT          DEFAULT 0 CHECK (stock_quantity >= 0),
    description     TEXT,
    photo           VARCHAR(255) DEFAULT NULL,
    FOREIGN KEY (supplier_id) REFERENCES suppliers (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (manufacturer_id) REFERENCES manufacturers (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX           idx_product_name (product_name),
    INDEX           idx_supplier_id (supplier_id),
    INDEX           idx_manufacturer_id (manufacturer_id),
    INDEX           idx_category_id (category_id),
    INDEX           idx_discount (discount),
    INDEX           idx_stock_quantity (stock_quantity)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Пункты выдачи
CREATE TABLE pickup_points
(
    id      INT AUTO_INCREMENT PRIMARY KEY,
    address VARCHAR(255) NOT NULL UNIQUE,
    INDEX   idx_address (address)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Заказы
CREATE TABLE orders
(
    order_number    INT AUTO_INCREMENT PRIMARY KEY,
    order_date      DATE NOT NULL,
    delivery_date   DATE NOT NULL,
    pickup_point_id INT  NOT NULL,
    client_id       INT  NOT NULL,
    pickup_code     INT  NOT NULL,
    status_id       INT  NOT NULL,
    FOREIGN KEY (pickup_point_id) REFERENCES pickup_points (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (client_id) REFERENCES users (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (status_id) REFERENCES order_statuses (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX           idx_order_date (order_date),
    INDEX           idx_delivery_date (delivery_date),
    INDEX           idx_client_id (client_id),
    INDEX           idx_status_id (status_id),
    CHECK (delivery_date >= order_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Таблица: Состав заказа (связь many-to-many между товарами и заказами)
CREATE TABLE order_items
(
    id              INT AUTO_INCREMENT PRIMARY KEY,
    order_id        INT         NOT NULL,
    product_article VARCHAR(20) NOT NULL,
    quantity        INT         NOT NULL CHECK (quantity > 0),
    FOREIGN KEY (order_id) REFERENCES orders (order_number) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (product_article) REFERENCES products (article) ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX           idx_order_id (order_id),
    INDEX           idx_product_article (product_article)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- Начальные данные для справочников
-- =====================================================

-- Роли
INSERT INTO roles (role_name)
VALUES ('Администратор'),
       ('Менеджер'),
       ('Авторизированный клиент'),
       ('Гость');

-- Статусы заказов
INSERT INTO order_statuses (status_name)
VALUES ('Новый'),
       ('Завершен');
