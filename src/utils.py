import json
import os
from datetime import datetime as dt

def save_data_to_file(data, filename):
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Ошибка сохранения в файл {filename}: {e}")
        return False


def load_data_from_file(filename):
    try:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Ошибка загрузки из файла {filename}: {e}")
    return None


def is_cache_valid(filename, max_age_hours=24):
    if not os.path.exists(filename):
        return False
    file_age = dt.now().timestamp() - os.path.getmtime(filename)
    return file_age < (max_age_hours * 3600)