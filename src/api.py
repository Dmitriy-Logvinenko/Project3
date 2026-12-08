# Импортируем необходимые данные
import json
from abc import ABC, abstractmethod
from pathlib import Path

import requests


# Создаём скелет для api-классов
class BaseAPI(ABC):
    """Абстрактный класс для получения данных api"""

    @abstractmethod
    def get(self, url: str, params: None=None):
        """Абстрактный метод для получения данных по url-ссылке"""
        pass


# Получениям данные разными способами
class API(BaseAPI):
    """Класс для получения api-данных по вакансиям"""

    def get(self, url: str, params: None=None):
        """Метод для получения данных по вакансиям через api"""
        # Добавил просто, чтобы было, тк api-hh недоступен
        return requests.get(url, params=params)

    @staticmethod
    def get_vacancies() -> dict:
        """Метод для получения данных по вакансиям через json-файл"""

        # Получаем путь до файла
        base_path = Path(__file__).resolve().parents[1]
        full_path = base_path / 'data' / 'hh_vacancies.json'

        # Открываем файл и сохраняем данные о вакансиях
        with open(full_path, 'r', encoding='UTF-8') as file:
            hh_vacancies = json.load(file)
            return hh_vacancies


# Быстрая проверка работоспособности
if __name__ == '__main__':
    api = API()
    print(api.get_vacancies())
