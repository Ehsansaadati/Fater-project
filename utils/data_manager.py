import json
import os

DATA_FOLDER = "data"

def load_data(filename):
    file_path = os.path.join(DATA_FOLDER, filename)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"خطا: فایل {filename} پیدا نشد.")
        return None
    except json.JSONDecodeError:
        print(f"خطا: فایل {filename} یک فایل JSON معتبر نیست.")
        return None

def save_data(data, filename):
    file_path = os.path.join(DATA_FOLDER, filename)
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except IOError as e:
        print(f"خطا در ذخیره فایل {filename}: {e}")
        return False