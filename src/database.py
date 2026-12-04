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
class DBCreate:
    """Класс создающий базу данных"""

    # Задаём параметры
    def __init__(self,
                 host='localhost',
                 database='postgres',
                 user='postgres',
                 port=5432,
                 password=my_password,
                 dbname='my_database'):
        """Метод для инициализации параметров с базовыми настройками"""

        self.host = host
        self.database = database
        self.user = user
        self.port = port
        self.__password = password # делаем пароль приватным
        self.dbname = dbname

    # Делаем пароль читаемым для класса
    def password(self):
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


# Быстрая проверка
if __name__ == '__main__':
    db = DBCreate()
    cr = db.create_database()
