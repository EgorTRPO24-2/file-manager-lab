"""
Основной класс файлового менеджера
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
import config
from users import UserManager
from archive import ArchiveManager


class FileManager:
    """Класс для управления файлами и папками"""

    def __init__(self, user_manager=None):
        self.root = config.BASE_DIR / config.WORK_DIR
        self.current = self.root
        self.user_manager = user_manager
        self.archive_manager = ArchiveManager()
        self._create_workspace()

    def _create_workspace(self):
        """Создает рабочую папку если её нет"""
        if not self.root.exists():
            self.root.mkdir(parents=True)

    def _check_path(self, path):
        """Проверяет путь на безопасность"""
        if not path:
            return self.current

        p = Path(path)
        if not p.is_absolute():
            p = self.current / p

        p = p.resolve()

        # Проверяем выход за пределы
        try:
            if self.user_manager and self.user_manager.current_user:
                user_dir = self.user_manager.get_user_dir()
                if user_dir:
                    p.relative_to(user_dir)
            else:
                p.relative_to(self.root)
        except ValueError:
            raise PermissionError("Нельзя выйти за пределы рабочей папки!")

        return p

    def check_quota(self, size):
        """Проверяет квоту"""
        if self.user_manager:
            allowed, free = self.user_manager.check_quota(size)
            if not allowed:
                raise PermissionError(f"Недостаточно места! Свободно: {self._format_size(free)}")
        return True

    def get_relative_path(self):
        """Показывает текущий путь"""
        try:
            if self.user_manager and self.user_manager.current_user:
                user_dir = self.user_manager.get_user_dir()
                if user_dir:
                    rel = self.current.relative_to(user_dir)
                    if str(rel) == '.':
                        return f"/users/{self.user_manager.current_user}"
                    return f"/users/{self.user_manager.current_user}/{rel}"

            rel = self.current.relative_to(self.root)
            if str(rel) == '.':
                return '/'
            return str(rel)
        except:
            return str(self.current)

    def list_dir(self, path=None):
        """Показывает содержимое"""
        target = self._check_path(path) if path else self.current

        if not target.exists():
            raise FileNotFoundError(f"Папка не найдена")

        if not target.is_dir():
            raise NotADirectoryError(f"Это не папка")

        items = []
        for item in sorted(target.iterdir()):
            if item.name.startswith('.') and item.name != '.quota':
                continue

            is_dir = item.is_dir()
            size = 0
            if not is_dir and item.is_file():
                size = item.stat().st_size

            items.append({
                'name': item.name,
                'type': 'DIR' if is_dir else 'FILE',
                'size': size,
                'path': item
            })

        return items

    def cd(self, path):
        """Смена директории"""
        if path == '..':
            new_path = self.current.parent
            try:
                if self.user_manager and self.user_manager.current_user:
                    user_dir = self.user_manager.get_user_dir()
                    if user_dir:
                        new_path.relative_to(user_dir)
                else:
                    new_path.relative_to(self.root)
                self.current = new_path
                return f"Перешли в: {self.get_relative_path()}"
            except:
                return "Нельзя выйти за пределы"

        new_dir = self._check_path(path)

        if not new_dir.exists():
            raise FileNotFoundError(f"Папка не найдена")

        if not new_dir.is_dir():
            raise NotADirectoryError(f"Это не папка")

        self.current = new_dir
        return f"Перешли в: {self.get_relative_path()}"

    def mkdir(self, name):
        """Создание папки"""
        new_dir = self._check_path(name)

        if new_dir.exists():
            raise FileExistsError(f"Папка уже существует")

        new_dir.mkdir()
        return f"[+] Папка создана: {name}"

    def rmdir(self, name, force=False):
        """Удаление папки"""
        target = self._check_path(name)

        if not target.exists():
            raise FileNotFoundError(f"Папка не найдена")

        if not target.is_dir():
            raise NotADirectoryError(f"Это не папка")

        try:
            if force:
                shutil.rmtree(target)
            else:
                target.rmdir()
            return f"[-] Папка удалена: {name}"
        except OSError:
            if not force:
                return f"Папка не пуста! Используйте 'rmdir {name} -f'"
            raise

    def touch(self, name):
        """Создание файла"""
        file_path = self._check_path(name)

        if file_path.exists():
            raise FileExistsError(f"Файл уже существует")

        self.check_quota(0)
        file_path.touch()
        return f"[+] Файл создан: {name}"

    def read_file(self, name):
        """Чтение файла"""
        file_path = self._check_path(name)

        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден")

        if file_path.is_dir():
            raise IsADirectoryError(f"Это папка")

        size = file_path.stat().st_size
        if size > config.MAX_PREVIEW_SIZE:
            return f"Файл слишком большой ({self._format_size(size)})"

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        return content

    def write_file(self, name, content, append=False):
        """Запись в файл"""
        file_path = self._check_path(name)

        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден")

        size_delta = len(content.encode('utf-8'))
        self.check_quota(size_delta)

        mode = 'a' if append else 'w'
        with open(file_path, mode, encoding='utf-8') as f:
            f.write(content)

        mode_text = "добавлено" if append else "записано"
        return f"[+] Данные {mode_text} в файл: {name}"

    def delete_file(self, name):
        """Удаление файла"""
        file_path = self._check_path(name)

        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден")

        if file_path.is_dir():
            raise IsADirectoryError(f"Это папка")

        file_path.unlink()
        return f"[-] Файл удален: {name}"

    def copy(self, source, dest):
        """Копирование"""
        src = self._check_path(source)
        dst = self._check_path(dest)

        if not src.exists():
            raise FileNotFoundError(f"Источник не найден")

        if src.is_dir():
            # Проверяем квоту для папки
            total_size = sum(f.stat().st_size for f in src.rglob('*') if f.is_file())
            self.check_quota(total_size)
            shutil.copytree(src, dst)
        else:
            self.check_quota(src.stat().st_size)
            shutil.copy2(src, dst)

        return f"[+] Скопировано: {source} -> {dest}"

    def move(self, source, dest):
        """Перемещение"""
        src = self._check_path(source)
        dst = self._check_path(dest)

        if not src.exists():
            raise FileNotFoundError(f"Источник не найден")

        shutil.move(str(src), str(dst))
        return f"[+] Перемещено: {source} -> {dest}"

    def rename(self, old, new):
        """Переименование"""
        old_path = self._check_path(old)
        new_path = self._check_path(new)

        if not old_path.exists():
            raise FileNotFoundError(f"Элемент не найден")

        if new_path.exists():
            raise FileExistsError(f"Элемент с именем {new} уже существует")

        old_path.rename(new_path)
        return f"[+] Переименовано: {old} -> {new}"

    def get_info(self, name):
        """Информация о файле/папке"""
        target = self._check_path(name)

        if not target.exists():
            raise FileNotFoundError(f"Элемент не найден")

        stat = target.stat()
        info = []
        info.append("=" * 40)
        info.append(f"Имя: {target.name}")
        info.append(f"Тип: {'Папка' if target.is_dir() else 'Файл'}")
        info.append(f"Путь: {target}")

        if target.is_file():
            info.append(f"Размер: {self._format_size(stat.st_size)}")

        info.append(f"Создан: {self._format_time(stat.st_ctime)}")
        info.append(f"Изменен: {self._format_time(stat.st_mtime)}")
        info.append("=" * 40)

        return '\n'.join(info)

    def search(self, pattern):
        """Поиск файлов"""
        results = []
        for item in self.current.rglob(pattern):
            if item.is_file():
                try:
                    rel_path = item.relative_to(self.current)
                    results.append(str(rel_path))
                except:
                    results.append(str(item))
        return results

    def get_tree(self, path=None, level=0):
        """Дерево папок"""
        target = self._check_path(path) if path else self.current

        if not target.is_dir():
            return ["Это не папка"]

        lines = []
        indent = "  " * level
        lines.append(f"{indent}📁 {target.name}/")

        try:
            for item in sorted(target.iterdir()):
                if item.is_dir():
                    lines.extend(self.get_tree(item, level + 1))
                else:
                    size = self._format_size(item.stat().st_size)
                    lines.append(f"{indent}  📄 {item.name} ({size})")
        except PermissionError:
            lines.append(f"{indent}  [Нет доступа]")

        return lines

    def get_quota_info(self):
        """Получает информацию о квоте"""
        if self.user_manager:
            return self.user_manager.get_quota_info()
        return None

    def create_archive(self, source, name, format='zip'):
        """Создает архив"""
        src = self._check_path(source)
        if format == 'zip':
            return self.archive_manager.create_zip(src, name)
        else:
            return self.archive_manager.create_tar(src, name, format)

    def extract_archive(self, archive, dest=None):
        """Распаковывает архив"""
        arch = self._check_path(archive)
        if dest:
            dest_path = self._check_path(dest)
        else:
            dest_path = None

        if arch.suffix == '.zip':
            return self.archive_manager.extract_zip(arch, dest_path)
        else:
            return self.archive_manager.extract_tar(arch, dest_path)

    def list_archive(self, archive):
        """Показывает содержимое архива"""
        arch = self._check_path(archive)
        return self.archive_manager.list_archive(arch)

    def _format_size(self, size):
        """Форматирует размер"""
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        else:
            return f"{size / (1024 * 1024 * 1024):.2f} GB"

    def _format_time(self, timestamp):
        """Форматирует время"""
        return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")