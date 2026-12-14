# Импортируем необходимые библиотеки
import os
from abc import ABC, abstractmethod

import dotenv
import psycopg2

from src.api import API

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
                 host: str = 'localhost',
                 database: str = 'postgres',
                 user: str = 'postgres',
                 port: int = 5432,
                 password: str | None = my_password,
                 dbname: str = 'vacancies_hh'):
        """Метод для инициализации параметров с базовыми настройками"""

        self.host = host
        self.database = database
        self.user = user
        self.port = port
        self.__password = password  # делаем пароль приватным
        self.dbname = dbname

    # Делаем пароль читаемым для класса
    def password(self):
        """Делает пароль читаемым для класса DBCreate"""
        return self.__password

    def get_conn_params(self, db_name: str | None = None) -> dict:
        """Возвращает словарь параметров для psycopg2.connect"""
        return {
            'host': self.host,
            'database': db_name or self.database,
            'user': self.user,
            'port': self.port,
            'password': self.__password
        }

    # Основной процесс создания
    def create_database(self) -> None:
        """Метод создающий базу данных"""
        # Проверка на случай ошибок
        try:
            # Создаём рабочее соединение
            conn = psycopg2.connect(**self.get_conn_params())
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

    def __init__(self, password: str | None = my_password) -> None:
        """Метод для инициализации данных таблицы"""
        # Переносим необходимые данные
        super().__init__(password=password)
        self.database = self.dbname

    # Основной процесс
    def create_table(self) -> None:
        """Создаёт взаимосвязанные таблицы"""
        # Защита от ошибок
        try:
            # Активация стабильного подключения
            conn = psycopg2.connect(**self.get_conn_params(self.dbname))
            conn.autocommit = True

            with conn.cursor() as cur:
                # Создаём вспомогательные таблицы
                cur.execute('''
                CREATE TABLE areas (
                    area_id serial PRIMARY KEY,
                    area_num varchar(50) NOT NULL,
                    area_name varchar(255) NOT NULL
                );

                CREATE TABLE salaries (
                    salary_id serial PRIMARY KEY,
                    salary_from int,
                    salary_to int,
                    currency varchar(50),
                    gross boolean NOT NULL
                );

                CREATE TABLE types (
                    type_id serial PRIMARY KEY,
                    type_name varchar(255) NOT NULL,
                    type_ru_name varchar(255) NOT NULL
                );

                CREATE TABLE employers (
                    employer_id serial PRIMARY KEY,
                    employer_num varchar(255) NOT NULL,
                    employer_name varchar(255) NOT NULL,
                    alternate_url text NOT NULL,
                    trusted boolean NOT NULL
                );

                CREATE TABLE snippets (
                    snippet_id serial PRIMARY KEY,
                    requirement text NOT NULL,
                    responsibility text NOT NULL
                );

                CREATE TABLE experiences (
                    experience_id serial PRIMARY KEY,
                    experience_type varchar(255) NOT NULL,
                    experience_name varchar(255) NOT NULL
                );

                CREATE TABLE employments (
                    employment_id serial PRIMARY KEY,
                    employment_type varchar(255) NOT NULL,
                    employment_name varchar(255) NOT NULL
                );

                CREATE TABLE schedules (
                    schedule_id serial PRIMARY KEY,
                    schedule_type varchar(255) NOT NULL,
                    schedule_name varchar(255) NOT NULL
                );

                ''')

                # Создаём основную таблицу
                cur.execute('''
                CREATE TABLE vacancies (
                    vacancy_id varchar(255) PRIMARY KEY,
                    vacancy_name varchar(255),
                    area_id int REFERENCES areas (area_id), -- наследуем значения
                    salary_id int REFERENCES salaries (salary_id),
                    type_id int REFERENCES types (type_id),
                    published_at date NOT NULL,
                    created_at date NOT NULL,
                    archived boolean NOT NULL,
                    employer_id int REFERENCES employers (employer_id),
                    snippet_id int REFERENCES snippets (snippet_id),
                    alternate_url varchar(255),
                    experience_id int REFERENCES experiences (experience_id),
                    employment_id int REFERENCES employments (employment_id),
                    schedule_id int REFERENCES schedules (schedule_id)
                );
                ''')
                conn.commit()

        # Текст при ошибке
        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))

    def filling_in_tables(self) -> list[dict] | None:
        hh_vacancies = API.get_vacancies()
        vacancies = hh_vacancies['items']

        areas_info = []
        salaries_info = []
        types_info = []
        employers_info = []
        snippets_info = []
        experiences_info = []
        employments_info = []
        schedules_info = []
        vacancies_info = []
        all_info = []

        num_id = 0

        conn = psycopg2.connect(**self.get_conn_params(self.dbname))
        conn.autocommit = True

        try:
            with conn.cursor() as cur:
                for item in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO areas (area_num, area_name)
                        VALUES (%s, %s)
                        RETURNING area_num, area_name;
                        ''', (
                            item['area']['id'],
                            item['area']['name']
                        )
                    )
                    areas_info.append(cur.fetchone())

                    cur.execute(
                        '''
                        INSERT INTO salaries (salary_from, salary_to, currency, gross)
                        VALUES (%s, %s, %s, %s)
                        RETURNING salary_from, salary_to, currency, gross;
                        ''', (
                            item['salary']['from'],
                            item['salary']['to'],
                            item['salary']['currency'],
                            item['salary']['gross']
                        )
                    )
                    salaries_info.append(cur.fetchone())

                    cur.execute(
                        '''
                        INSERT INTO types (type_name, type_ru_name)
                        VALUES (%s, %s)
                        RETURNING type_name, type_ru_name;
                        ''', (
                            item['type']['id'],
                            item['type']['name']
                        )
                    )
                    types_info.append(cur.fetchone())

                    cur.execute(
                        '''
                        INSERT INTO employers (employer_num, employer_name, alternate_url, trusted)
                        VALUES (%s, %s, %s, %s)
                        RETURNING employer_num, employer_name, alternate_url, trusted;
                        ''', (
                            item['employer']['id'],
                            item['employer']['name'],
                            item['employer']['alternate_url'],
                            item['employer']['trusted']
                        )
                    )
                    employers_info.append(cur.fetchone())

                    cur.execute(
                        '''
                        INSERT INTO snippets (requirement, responsibility)
                        VALUES (%s, %s)
                        RETURNING requirement, responsibility;
                        ''', (
                            item['snippet']['requirement'],
                            item['snippet']['responsibility']
                        )
                    )
                    snippets_info.append(cur.fetchone())

                    cur.execute(
                        '''
                        INSERT INTO experiences (experience_type, experience_name)
                        VALUES (%s, %s)
                        RETURNING experience_type, experience_name;
                        ''', (
                            item['experience']['id'],
                            item['experience']['name']
                        )
                    )
                    experiences_info.append(cur.fetchone())

                    cur.execute(
                        '''
                        INSERT INTO employments (employment_type, employment_name)
                        VALUES (%s, %s)
                        RETURNING employment_type, employment_name;
                        ''', (
                            item['employment']['id'],
                            item['employment']['name']
                        )
                    )
                    employments_info.append(cur.fetchone())

                    cur.execute(
                        '''
                        INSERT INTO schedules (schedule_type, schedule_name)
                        VALUES (%s, %s)
                        RETURNING schedule_type, schedule_name;
                        ''', (
                            item['schedule']['id'],
                            item['schedule']['name']
                        )
                    )
                    schedules_info.append(cur.fetchone())

                    num_id += 1
                    cur.execute(
                        '''
                        INSERT INTO vacancies (
                            vacancy_id,
                            vacancy_name,
                            area_id,
                            salary_id,
                            type_id,
                            published_at,
                            created_at,
                            archived,
                            employer_id,
                            snippet_id,
                            alternate_url,
                            experience_id,
                            employment_id,
                            schedule_id
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING
                            vacancy_id,
                            vacancy_name,
                            area_id,
                            salary_id,
                            type_id,
                            published_at,
                            created_at,
                            archived,
                            employer_id,
                            snippet_id,
                            alternate_url,
                            experience_id,
                            employment_id,
                            schedule_id;
                        ''', (
                            item['id'],
                            item['name'],
                            num_id,  # Замена area serial для psycopg2
                            num_id,  # для salary
                            num_id,  # type
                            item['published_at'],
                            item['created_at'],
                            item['archived'],
                            num_id,  # employer
                            num_id,  # snippet
                            item['alternate_url'],
                            num_id,  # experience
                            num_id,  # employment
                            num_id,  # schedule
                        )
                    )
                    vacancies_info.append(cur.fetchone())
                all_info.append(
                    {
                        'areas_info': areas_info,
                        'salaries_info': salaries_info,
                        'types_info': types_info,
                        'employers_info': employers_info,
                        'snippets_info': snippets_info,
                        'experiences_info': experiences_info,
                        'employments_info': employments_info,
                        'schedules_info': schedules_info,
                        'vacancies_info': vacancies_info
                    }
                )
            return all_info
        except Exception as e:
            print(e)
            return None


# Быстрая проверка
if __name__ == '__main__':
    db = DBCreate()
    db.create_database()

    ct = CreateTable()
    ct.create_table()

    info = ct.filling_in_tables()
    print(info)
