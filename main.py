from src.create import DBCreate, CreateTable
from src.manager import DBManager


def main():
    print('Привет, друг!\n'
          'Это программа сделана для создания базы данных, таблиц, и взаимодействия с ними.')

    db_create = DBCreate()
    db_create.get_conn_params()
    db_create.create_database()

    create_table = CreateTable()
    create_table.create_table()
    create_table.filling_in_tables()

    print('Возможные запросы:\n'
          '1. Получить список всех компаний и количеством вакансий для каждой.\n'
          '2. Получить список вакансий с названием компании, вакансии, зарплаты и ссылки на вакансию.\n'
          '3. Получить среднюю зарплату по вакансиям.\n'
          '4. Получить список вакансий, у которых зарплата выше средней.\n'
          '5. Получить список вакансий по заданным словам')

    while True:
        user_input = input('Выбери один из возможных запросов или напиши "Выход": ')
        get = DBManager()

        if user_input == '1':
            get_1 = get.get_companies_and_vacancies_count()
            print(get_1)

        if user_input == '2':
            get_2 = get.get_all_vacancies()
            print(get_2)

        if user_input == '3':
            get_3 = get.get_avg_salary()
            print(get_3)

        if user_input == '4':
            get_4 = get.get_vacancies_with_higher_salary()
            print(get_4)

        if user_input == '5':
            user_keyword = input('Введите слова через запятую: ')
            get_5 = get.get_vacancies_with_keyword(user_keyword)
            print(get_5)

        if user_input.title() == 'Выход':
            print('До новых встреч, дружище!')
            break

        if not user_input.title() in ('1', '2', '3', '4', '5', 'Выход'):
            print('Хм... Хмм... Что-то не то.\n'
                  'Попробуй ввести цифру запроса или "Выход".')


if __name__ == '__main__':
    main()
