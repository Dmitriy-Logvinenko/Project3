# Импортируем необходимые библиотеки
import os
from abc import ABC, abstractmethod

from src.api import API

import dotenv
import psycopg2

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
                 host: str='localhost',
                 database: str='postgres',
                 user: str='postgres',
                 port: int=5432,
                 password: str | None=my_password,
                 dbname: str='vacancies_hh'):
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

    def get_conn_params(self, db_name: str | None=None):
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

    def __init__(self, password: str | None=my_password) -> None:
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
                CREATE TABLE area (
                    area_id serial PRIMARY KEY,
                    area_num varchar(50) NOT NULL,
                    area_name varchar(255) NOT NULL
                );

                CREATE TABLE salary (
                    salary_id serial PRIMARY KEY,
                    salary_from int,
                    salary_to int,
                    currency varchar(50),
                    gross boolean NOT NULL
                );

                CREATE TABLE type (
                    type_id serial PRIMARY KEY,
                    type_name varchar(255) NOT NULL,
                    type_ru_name varchar(255) NOT NULL
                );

                CREATE TABLE employer (
                    employer_id serial PRIMARY KEY,
                    employer_num varchar(255) NOT NULL,
                    employer_name varchar(255) NOT NULL,
                    alternate_url text NOT NULL,
                    trusted boolean NOT NULL
                );

                CREATE TABLE snippet (
                    snippet_id serial PRIMARY KEY,
                    requirement text NOT NULL,
                    responsibility text NOT NULL
                );

                CREATE TABLE experience (
                    experience_id serial PRIMARY KEY,
                    experience_type varchar(255) NOT NULL,
                    experience_name varchar(255) NOT NULL
                );

                CREATE TABLE employment (
                    employment_id serial PRIMARY KEY,
                    employment_type varchar(255) NOT NULL,
                    employment_name varchar(255) NOT NULL
                );

                CREATE TABLE schedule (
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
                    area_id int REFERENCES area (area_id), -- наследуем значения
                    salary_id int REFERENCES salary (salary_id),
                    type_id int REFERENCES type (type_id),
                    published_at date NOT NULL,
                    created_at date NOT NULL,
                    archived boolean NOT NULL,
                    employer_id int REFERENCES employer (employer_id),
                    snippet_id int REFERENCES snippet (snippet_id),
                    alternate_url varchar(255),
                    experience_id int REFERENCES experience (experience_id),
                    employment_id int REFERENCES employment (employment_id),
                    schedule_id int REFERENCES schedule (schedule_id)
                );
                ''')
                conn.commit()

        # Текст при ошибке
        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))

    def filling_in_tables(self) -> List[Tuple]:
        hh_vacancies = API.get_vacancies()
        vacancies = hh_vacancies['items']

        area_info = []
        salary_info = []
        type_info = []
        employer_info = []
        snippet_info = []
        experience_info = []
        employment_info = []
        schedule_info = []
        vacancies_info = []
        all_info = []

        num_id = 0

        conn = psycopg2.connect(**self.get_conn_params(self.dbname))
        conn.autocommit = True

        try:
            with conn.cursor() as cur:
                for area in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO area (area_num, area_name)
                        VALUES (%s, %s)
                        RETURNING area_num, area_name;
                        ''', (
                            area['area']['id'],
                            area['area']['name']
                        )
                    )
                    area_info.append(cur.fetchone())
                for salary in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO salary (salary_from, salary_to, currency, gross)
                        VALUES (%s, %s, %s, %s)
                        RETURNING salary_from, salary_to, currency, gross;
                        ''', (
                            salary['salary']['from'],
                            salary['salary']['to'],
                            salary['salary']['currency'],
                            salary['salary']['gross']
                        )
                    )
                    salary_info.append(cur.fetchone())
                for typp in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO type (type_name, type_ru_name)
                        VALUES (%s, %s)
                        RETURNING type_name, type_ru_name;
                        ''', (
                            typp['type']['id'],
                            typp['type']['name']
                        )
                    )
                    type_info.append(cur.fetchone())
                for employer in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO employer (employer_num, employer_name, alternate_url, trusted)
                        VALUES (%s, %s, %s, %s)
                        RETURNING employer_num, employer_name, alternate_url, trusted;
                        ''', (
                            employer['employer']['id'],
                            employer['employer']['name'],
                            employer['employer']['alternate_url'],
                            employer['employer']['trusted']
                        )
                    )
                    employer_info.append(cur.fetchone())
                for snippet in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO snippet (requirement, responsibility)
                        VALUES (%s, %s)
                        RETURNING requirement, responsibility;
                        ''', (
                            snippet['snippet']['requirement'],
                            snippet['snippet']['responsibility']
                        )
                    )
                    snippet_info.append(cur.fetchone())
                for experience in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO experience (experience_type, experience_name)
                        VALUES (%s, %s)
                        RETURNING experience_type, experience_name;
                        ''', (
                            experience['experience']['id'],
                            experience['experience']['name']
                        )
                    )
                    experience_info.append(cur.fetchone())
                for employment in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO employment (employment_type, employment_name)
                        VALUES (%s, %s)
                        RETURNING employment_type, employment_name;
                        ''', (
                            employment['employment']['id'],
                            employment['employment']['name']
                        )
                    )
                    employment_info.append(cur.fetchone())
                for schedule in vacancies:
                    cur.execute(
                        '''
                        INSERT INTO schedule (schedule_type, schedule_name)
                        VALUES (%s, %s)
                        RETURNING schedule_type, schedule_name;
                        ''', (
                            schedule['schedule']['id'],
                            schedule['schedule']['name']
                        )
                    )
                    schedule_info.append(cur.fetchone())
                for vacancy in vacancies:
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
                            vacancy['id'],
                            vacancy['name'],
                            num_id,  # Замена area serial для psycopg2
                            num_id,  # для salary
                            num_id,  # type
                            vacancy['published_at'],
                            vacancy['created_at'],
                            vacancy['archived'],
                            num_id,  # employer
                            num_id,  # snippet
                            vacancy['alternate_url'],
                            num_id,  # experience
                            num_id,  # employment
                            num_id,  # schedule
                        )
                    )
                    vacancies_info.append(cur.fetchone())
                all_info.append(
                    {
                        'area_info': area_info,
                        'salary_info': salary_info,
                        'type_info': type_info,
                        'employer_info': employer_info,
                        'snippet_info': snippet_info,
                        'experience_info': experience_info,
                        'employment_info': employment_info,
                        'schedule_info': schedule_info,
                        'vacancies_info': vacancies_info
                }
                )
            return all_info
        except Exception as e:
            print(e)

# Быстрая проверка
if __name__ == '__main__':
    db = DBCreate()
    db.create_database()

    ct = CreateTable()
    ct.create_table()

    info = ct.filling_in_tables()
    print(info)
