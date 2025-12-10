import requests
import time
import json
import os
# sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'config'))

from settings import URL
from utils import is_cache_valid, save_data_to_file, load_data_from_file


def get_cache_path(cache_filename):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    full_path = os.path.join(project_root, 'data', 'cache', cache_filename)
    lab4_name = "lab_4"
    idx = full_path.find(lab4_name)
    short_path = full_path
    if idx != -1:
        short_path = full_path[idx:]
        print(f"Кэщ будет сохранен в: {short_path}")
    return short_path
    # return os.path.join(project_root, 'data', 'cache', cache_filename)

def make_request(params, timeout=60):
    try:
        response = requests.get(URL, params=params, timeout=timeout)
        return response
    except requests.exceptions.Timeout:
        print("Таймаут запроса")
        return None
    except Exception as e:
        print(f"Ошибка запроса: {e}")
        return None


def handle_rate_limit(response):
    if response.status_code == 429:
        retry_after = int(response.headers.get('Retry-After', 60))
        print(f"Слишком много запросов. Ждем {retry_after} секунд...")
        time.sleep(retry_after)
        return True
    return False


def process_response(response):
    if response is None:
        return None

    if response.status_code != 200:
        print(f"Ошибка HTTP {response.status_code}")
        print(f"Текст: {response.text[:200]}")
        return None

    try:
        return response.json()
    except json.JSONDecodeError:
        print("Ошибка декодирования JSON")
        return None


def get_issues_batch(jql_query, start_at, max_results=1000, fields=None, expand=None):
    params = {'jql': jql_query, 'startAt': start_at, 'maxResults': max_results}
    if fields:
        if isinstance(fields, list):
            params['fields'] = ','.join(fields)
        else:
            params['fields'] = fields

    if expand:
        params['expand'] = expand
    response = make_request(params)

    if response is None:
        return [], 0

    if handle_rate_limit(response):
        response = make_request(params)
        if response is None:
            return [], 0

    data = process_response(response)
    if data is None:
        return [], 0

    issues = data.get('issues', [])
    total = data.get('total', 0)
    return issues, total


def fetch_all_issues_paginated(jql_query, fields=None, expand=None, max_results=1000):

    print(f"Запрос: {jql_query}")
    if expand:
        print(f"expand: {expand}")
    all_issues = []
    start_at = 0
    total_expected = None
    batch_count = 0

    while True:
        batch_count += 1
        print(f"Партия #{batch_count}: позиция {start_at}")
        issues, total = get_issues_batch(
            jql_query,
            start_at,
            max_results,
            fields,
            expand
        )

        if not issues:
            print("Больше задач нет")
            break
        if start_at == 0:
            total_expected = total
            print(f"Всего задач найдено: {total_expected}")

        all_issues.extend(issues)
        print(f"Получено: {len(issues)} задач, всего: {len(all_issues)}")

        if total_expected:
            progress = (len(all_issues) / total_expected) * 100
            print(f"Прогресс: {progress:.1f}%")

        if len(issues) < max_results:
            print("Получена последняя партия")
            break

        start_at += len(issues)
        time.sleep(1)

    return all_issues


def get_all_issues(jql_query, fields=None, expand=None, cache_file=None, use_cache=True):
    cache_path = None
    if cache_file:
        cache_path = get_cache_path(cache_file)
        print(f"Кэш будет сохранен в: {cache_path}")

    if use_cache and cache_path and is_cache_valid(cache_file):
        print(f"Используем кэшированные данные из {cache_path}")
        cached_data = load_data_from_file(cache_path)
        if cached_data is not None:
            return cached_data

    print(f"Начинаем сбор данных...")
    print(f"JQL: {jql_query}")

    all_issues = fetch_all_issues_paginated(jql_query, fields, expand)
    if not all_issues:
        print("Не удалось получить задачи")
        return []

    if cache_path and save_data_to_file(all_issues, cache_path):
        print(f"Данные сохранены в кэш: {cache_path}")

    print(f"Готово! Получено {len(all_issues)} задач")
    return all_issues