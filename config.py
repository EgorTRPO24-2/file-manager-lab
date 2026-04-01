"""
Конфигурация файлового менеджера
"""

import os
from pathlib import Path

# Базовая директория
BASE_DIR = Path(__file__).parent

# Пользовательская директория
USERS_DIR = BASE_DIR / "users"

# Рабочая директория (для обычного режима)
WORK_DIR = "my_workspace"

# Команда очистки экрана
CLEAR_COMMAND = 'cls' if os.name == 'nt' else 'clear'

# Максимальный размер файла для предпросмотра (в байтах)
MAX_PREVIEW_SIZE = 1024 * 1024  # 1 MB

# Квота дискового пространства для пользователя (в байтах)
DEFAULT_QUOTA = 100 * 1024 * 1024  # 100 MB

# Поддерживаемые форматы
TEXT_EXTENSIONS = ['.txt', '.py', '.json', '.md', '.csv', '.xml', '.html', '.css', '.js']

# Псевдографические символы
SYMBOLS = {
    'border_h': '─',
    'border_v': '│',
    'corner_tl': '┌',
    'corner_tr': '┐',
    'corner_bl': '└',
    'corner_br': '┘',
    'branch': '├',
    'leaf': '└',
    'line': '│',
    'folder': '📁',
    'file': '📄',
    'arrow': '→',
    'checkbox_checked': '☒',
    'checkbox_unchecked': '☐',
}