# Импортируем необходимые библиотеки
import psycopg2
import os
import dotenv
from abc import ABC, abstractmethod

# Достаём из чулана пароль
dotenv.load_dotenv()
my_password = os.getenv("MY_PASSWORD")


# Создаём скелет
class BaseCreate(ABC):
    """Абстрактный класс для создания базы данных"""

    @abstractmethod
    def __init__(self):
        """Абстрактный метод для инициализации параметров"""
        pass

    @abstractmethod
    def create_database(self):
        """Абстрактный метод для создания базы данных"""
        pass


# Создаём базу данных
class DBCreate(BaseCreate):
    """Класс создающий базу данных"""

    # Задаём параметры
    def __init__(self,
                 host='localhost',
                 database='postgres',
                 user='postgres',
                 port=5432,
                 password=my_password,
                 dbname='vacancies_hh'):
        """Метод для инициализации параметров с базовыми настройками"""

        self.host = host
        self.database = database
        self.user = user
        self.port = port
        self.__password = password # делаем пароль приватным
        self.dbname = dbname

    # Делаем пароль читаемым для класса
    def password(self):
        """Делает пароль читаемым для класса DBCreate"""
        return self.__password

    # Основной процесс создания
    def create_database(self):
        """Метод создающий базу данных"""

        # Задаём начальные параметры
        conn_params = {
            'host': self.host,
            'database': self.database,
            'user': self.user,
            'port': self.port,
            'password': self.__password
        }

        # Проверка на случай ошибок
        try:
            # Создаём рабочее соединение
            conn = psycopg2.connect(**conn_params)
            conn.autocommit = True

            # Применяем код-создания с сохранением
            with conn.cursor() as cur:
                cur.execute(f'CREATE DATABASE {self.dbname};')
                conn.commit()
            conn.close()

        # Читаем, что пошло не так
        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))


# Создаём таблицы
class CreateTable(DBCreate):
    """Класс для создания таблиц"""

    def __init__(self):
        """Метод для инициализации данных таблицы"""
        # Переносим необходимые данные
        super().__init__()
        self.__password = my_password
        self.database = self.dbname

    # Снова читаемость пароля
    def password(self):
        """Метод для читаемости пароля классом CreateTable"""
        return self.__password

    # Основной процесс
    def create_table(self):
        """Создаёт взаимосвязанные таблицы"""
        conn_params = {
            'host': self.host,
            'database': self.dbname,
            'user': self.user,
            'port': self.port,
            'password': self.__password
        }

        # Защита от ошибок
        try:
            # Активация стабильного подключения
            conn = psycopg2.connect(**conn_params)
            conn.autocommit = True

            with conn.cursor() as cur:
                # Создаём вспомогательные таблицы
                cur.execute(f'''
                CREATE TABLE area (
                    id varchar(50) PRIMARY KEY,
                    name varchar(255) NOT NULL
                );
                
                CREATE TABLE salary (
                    salary_from int PRIMARY KEY,
                    salary_to int,
                    currency varchar(50),
                    gross boolean NOT NULL
                );
                
                CREATE TABLE type (
                    id varchar(50) PRIMARY KEY,
                    name varchar(255) NOT NULL
                );
                
                CREATE TABLE employer (
                    id varchar(50) PRIMARY KEY,
                    name varchar(255) NOT NULL,
                    alternate_url text NOT NULL,
                    trusted boolean NOT NULL
                );
                
                CREATE TABLE snippet (
                    requirement text PRIMARY KEY,
                    responsibility text NOT NULL
                );
                
                CREATE TABLE experience (
                    id varchar(50) PRIMARY KEY,
                    name varchar(255) NOT NULL
                );
                
                CREATE TABLE employment (
                    id varchar(50) PRIMARY KEY,
                    name varchar(255) NOT NULL
                );
                
                CREATE TABLE schedule (
                    id varchar(50) PRIMARY KEY,
                    name varchar(255) NOT NULL
                );
                
                ''')

                # Создаём основную таблицу
                cur.execute(f'''
                CREATE TABLE vacancies (
                    id int PRIMARY KEY,
                    name varchar(50),
                    area varchar(50) NOT NULL REFERENCES area (id), -- наследуем значения
                    salary int REFERENCES salary (salary_from),
                    type varchar(100) NOT NULL REFERENCES type (id),
                    published_at date NOT NULL,
                    created_at date NOT NULL,
                    archived boolean NOT NULL,
                    employer varchar(50) NOT NULL REFERENCES employer (id),
                    snippet varchar(100) NOT NULL REFERENCES snippet (requirement),
                    alternate_url varchar(100),
                    experience varchar(50) NOT NULL REFERENCES experience (id),
                    employment varchar(50) NOT NULL REFERENCES employment (id),
                    schedule varchar(50) NOT NULL REFERENCES schedule (id)
                );
                ''')
                conn.commit()

        # Текст при ошибке
        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))


# Быстрая проверка
if __name__ == '__main__':
    db = DBCreate()
    cr = db.create()

    tb = CreateTable()
    ct = tb.create_table()
