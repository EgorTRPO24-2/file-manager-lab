"""
Управление пользователями
Регистрация, авторизация, персональные директории
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime
import config


class UserManager:
    """Класс для управления пользователями"""

    def __init__(self):
        self.users_file = config.USERS_DIR / "users.json"
        self.current_user = None
        self._init_system()

    def _init_system(self):
        """Инициализация системы пользователей"""
        if not config.USERS_DIR.exists():
            config.USERS_DIR.mkdir()

        if not self.users_file.exists():
            self._save_users({})

    def _save_users(self, users):
        """Сохраняет данные пользователей"""
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=4, ensure_ascii=False)

    def _load_users(self):
        """Загружает данные пользователей"""
        if self.users_file.exists():
            with open(self.users_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _hash_password(self, password):
        """Хеширует пароль"""
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, username, password):
        """Регистрация нового пользователя"""
        if not username or not password:
            return False, "Имя пользователя и пароль не могут быть пустыми"

        users = self._load_users()

        if username in users:
            return False, "Пользователь уже существует"

        # Создаем персональную директорию
        user_dir = config.USERS_DIR / username
        user_dir.mkdir(exist_ok=True)

        # Создаем файл квоты
        quota_file = user_dir / ".quota"
        with open(quota_file, 'w') as f:
            f.write(str(config.DEFAULT_QUOTA))

        # Сохраняем пользователя
        users[username] = {
            'password': self._hash_password(password),
            'created': datetime.now().isoformat(),
            'quota': config.DEFAULT_QUOTA,
            'used_space': 0
        }

        self._save_users(users)
        return True, f"Пользователь {username} успешно зарегистрирован"

    def login(self, username, password):
        """Вход пользователя"""
        users = self._load_users()

        if username not in users:
            return False, "Пользователь не найден"

        if users[username]['password'] != self._hash_password(password):
            return False, "Неверный пароль"

        self.current_user = username
        self.user_dir = config.USERS_DIR / username

        # Обновляем использованное пространство
        self._update_used_space()

        return True, f"Добро пожаловать, {username}!"

    def logout(self):
        """Выход пользователя"""
        self.current_user = None
        return "Вы вышли из системы"

    def _update_used_space(self):
        """Обновляет информацию об использованном пространстве"""
        if not self.current_user:
            return

        users = self._load_users()
        total_size = 0

        for item in self.user_dir.rglob('*'):
            if item.is_file() and item.name != '.quota':
                total_size += item.stat().st_size

        users[self.current_user]['used_space'] = total_size
        self._save_users(users)

    def get_quota_info(self):
        """Получает информацию о квоте"""
        if not self.current_user:
            return None

        users = self._load_users()
        user_data = users[self.current_user]

        used = user_data['used_space']
        quota = user_data['quota']
        percent = (used / quota * 100) if quota > 0 else 0

        return {
            'used': used,
            'quota': quota,
            'percent': percent,
            'free': quota - used
        }

    def check_quota(self, file_size):
        """Проверяет, не превысит ли файл квоту"""
        if not self.current_user:
            return True, 0

        quota_info = self.get_quota_info()
        if not quota_info:
            return True, 0

        if quota_info['free'] < file_size:
            return False, quota_info['free']

        return True, quota_info['free']

    def get_user_dir(self):
        """Возвращает директорию текущего пользователя"""
        if self.current_user:
            return self.user_dir
        return None