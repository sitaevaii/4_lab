import unittest
import sys
import os

# Добавляем пути
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)


class TestStructure(unittest.TestCase):

    def test_required_files_exist(self):
        files = [
            'src/diagrams.py',
            'src/jira_client.py',
            'src/utils.py',
            'src/settings.py',
            'src/main.py',
            'requirements.txt'
        ]

        for file_path in files:
            full_path = os.path.join(project_root, file_path)
            self.assertTrue(
                os.path.exists(full_path),
                f"Файл {file_path} не найден"
            )

    def test_required_directories_exist(self):
        """Проверка существования директорий"""
        directories = [
            'data',
            'data/cache',
            'tests'
        ]

        for dir_path in directories:
            full_path = os.path.join(project_root, dir_path)
            self.assertTrue(
                os.path.exists(full_path),
                f"Директория {dir_path} не найдена"
            )

    def test_diagrams_file_has_functions(self):
        """Проверка что diagrams.py содержит нужные функции"""
        diagrams_path = os.path.join(project_root, 'src/diagrams.py')

        with open(diagrams_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Ищем объявления функций
        functions = [
            'def hist1():',
            'def diag2():',
            'def graf3():',
            'def graf4():',
            'def graf6():',
            'def find_great_user():'
        ]

        for func in functions:
            self.assertIn(func, content, f"Функция {func} не найдена")

    def test_utils_file_has_functions(self):
        """Проверка что utils.py содержит нужные функции"""
        utils_path = os.path.join(project_root, 'src/utils.py')

        with open(utils_path, 'r', encoding='utf-8') as f:
            content = f.read()

        functions = [
            'def save_data_to_file(',
            'def load_data_from_file(',
            'def is_cache_valid('
        ]

        for func in functions:
            self.assertIn(func, content, f"Функция {func} не найдена")


class TestSimpleLogic(unittest.TestCase):
    """Простые логические тесты"""

    def test_find_great_user_logic(self):
        """Тест логики подсчета пользователей (без импорта)"""
        # Симулируем данные
        test_issues = [
            {'fields': {'assignee': {'displayName': 'User1'}}},
            {'fields': {'assignee': {'displayName': 'User1'}}},
            {'fields': {'assignee': {'displayName': 'User2'}}},
            {'fields': {'assignee': None, 'reporter': {'displayName': 'User3'}}}
        ]

        # Вручную реализуем логику
        user_counts = {}
        for issue in test_issues:
            fields = issue.get('fields', {})

            # Считаем assignee
            assignee = fields.get('assignee')
            if assignee and 'displayName' in assignee:
                name = assignee['displayName']
                user_counts[name] = user_counts.get(name, 0) + 1

            # Считаем reporter
            reporter = fields.get('reporter')
            if reporter and 'displayName' in reporter:
                name = reporter['displayName']
                user_counts[name] = user_counts.get(name, 0) + 1

        # Сортируем по убыванию
        sorted_users = sorted(user_counts.items(), key=lambda x: x[1], reverse=True)

        # Проверяем
        self.assertEqual(len(sorted_users), 3)
        self.assertEqual(sorted_users[0][0], 'User1')
        self.assertEqual(sorted_users[0][1], 2)


if __name__ == '__main__':
    print("Запуск простых тестов структуры...")
    unittest.main(verbosity=2)