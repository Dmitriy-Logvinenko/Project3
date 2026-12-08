# Импорт библиотек
from abc import ABC, abstractmethod

import psycopg2

from src.create import DBCreate, my_password


# Скелет для классов
class BaseManager(ABC):
    @abstractmethod
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @abstractmethod
    def get_companies_and_vacancies_count(self) -> list[tuple] | None:
        pass

    @abstractmethod
    def get_all_vacancies(self) -> list[tuple] | None:
        pass

    @abstractmethod
    def get_avg_salary(self) -> list[tuple] | None:
        pass

    @abstractmethod
    def get_vacancies_with_higher_salary(self) -> list[tuple] | None:
        pass

    @abstractmethod
    def get_vacancies_with_keyword(self, keyword) -> list[tuple] | None:
        pass


# Создаём класс для взаимодействия с таблицами
class DBManager(DBCreate, BaseManager):
    """Инициализирует данные для подключения к базе данных"""

    def __init__(self, password=my_password):
        super().__init__(password=password)
        self.database = self.dbname

    def get_companies_and_vacancies_count(self) -> list[tuple] | None:
        """Получает список всех компаний и количество вакансий у каждой компании"""

        try:
            conn = psycopg2.connect(**self.get_conn_params())
            conn.autocommit = True

            with conn.cursor() as cur:
                cur.execute(
                    '''
                    SELECT employer_name, COUNT(*) as count_vacancies
                    FROM employers
                    GROUP BY employer_name;
                    '''
                )
                count_vacancies = cur.fetchall()

                return count_vacancies

        # В случае ошибки выведет текст
        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))
            return None

    def get_all_vacancies(self) -> list[tuple] | None:
        """
        Получает список всех вакансий с указанием названия компании, названия вакансии и зарплаты и ссылки на вакансию
        """

        try:
            conn = psycopg2.connect(**self.get_conn_params())
            conn.autocommit = True

            with conn.cursor() as cur:
                cur.execute(
                    '''
                    SELECT employer_name, vacancy_name, salary_from, salary_to, vacancies.alternate_url
                    FROM vacancies
                    JOIN salaries USING(salary_id)
                    JOIN employers USING(employer_id);
                    '''
                )
                list_vacancies = cur.fetchall()

                return list_vacancies

        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))
            return None

    def get_avg_salary(self) -> list[tuple] | None:
        """Получает среднюю зарплату по вакансиям"""

        try:
            conn = psycopg2.connect(**self.get_conn_params())
            conn.autocommit = True

            with conn.cursor() as cur:
                cur.execute(
                    '''
                    SELECT DISTINCT vacancy_name, AVG(salary_to - salary_from) AS salaries
                    FROM vacancies
                    JOIN salaries USING(salary_id)
                    GROUP BY vacancy_name;
                    '''
                )
                avg_salary = cur.fetchall()

                return avg_salary

        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))
            return None

    def get_vacancies_with_higher_salary(self) -> list[tuple] | None:
        """Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям"""

        try:
            conn = psycopg2.connect(**self.get_conn_params())
            conn.autocommit = True

            with conn.cursor() as cur:
                cur.execute(
                    '''
                    SELECT *
                    FROM vacancies
                    JOIN salaries USING(salary_id)
                    WHERE salary_to - salary_from > (SELECT AVG(salary_to - salary_from) FROM salaries)
                    '''
                )
                upper_salary = cur.fetchall()

                return upper_salary

        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))
            return None

    def get_vacancies_with_keyword(self, keyword: str) -> list[tuple] | None:
        """Получает список всех вакансий, в названии которых содержатся переданные в метод слова, например python"""

        try:
            list_keyword = keyword.split()

            conn = psycopg2.connect(**self.get_conn_params())
            conn.autocommit = True

            with conn.cursor() as cur:
                for word in list_keyword:
                    cur.execute(
                        f'''
                        SELECT *
                        FROM vacancies
                        WHERE vacancy_name LIKE '%{word}%'
                        OR vacancy_name LIKE '%{word.title()}%';
                        '''
                    )
                    vacancies_with_keyword = cur.fetchall()

                return vacancies_with_keyword

        except UnicodeDecodeError as e:
            print("Ошибка PostgreSQL:", e.object.decode('cp1251', errors='replace'))
            return None


# Быстрая проверка работы
if __name__ == '__main__':
    db = DBManager()
    print(db.get_companies_and_vacancies_count())
    print(db.get_all_vacancies())
    print(db.get_avg_salary())
    print(db.get_vacancies_with_higher_salary())
    print(db.get_vacancies_with_keyword('python'))
