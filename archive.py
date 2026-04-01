"""
Работа с архивами
Архивация и разархивация файлов и папок
"""

import zipfile
import tarfile
import shutil
from pathlib import Path
from datetime import datetime


class ArchiveManager:
    """Класс для работы с архивами"""

    @staticmethod
    def create_zip(source_path, archive_name):
        """Создает ZIP архив"""
        source = Path(source_path)
        if not source.exists():
            raise FileNotFoundError(f"Источник не найден: {source_path}")

        archive_path = source.parent / f"{archive_name}.zip"

        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            if source.is_dir():
                for file in source.rglob('*'):
                    if file.is_file():
                        arcname = file.relative_to(source.parent)
                        zipf.write(file, arcname)
            else:
                zipf.write(source, source.name)

        return f"[+] Архив создан: {archive_path.name}"

    @staticmethod
    def create_tar(source_path, archive_name, compression='gz'):
        """Создает TAR архив (сжатие gz или bz2)"""
        source = Path(source_path)
        if not source.exists():
            raise FileNotFoundError(f"Источник не найден: {source_path}")

        if compression == 'gz':
            mode = 'w:gz'
            ext = '.tar.gz'
        elif compression == 'bz2':
            mode = 'w:bz2'
            ext = '.tar.bz2'
        else:
            mode = 'w'
            ext = '.tar'

        archive_path = source.parent / f"{archive_name}{ext}"

        with tarfile.open(archive_path, mode) as tarf:
            tarf.add(source, arcname=source.name)

        return f"[+] Архив создан: {archive_path.name}"

    @staticmethod
    def extract_zip(archive_path, extract_to=None):
        """Разархивирует ZIP файл"""
        archive = Path(archive_path)
        if not archive.exists():
            raise FileNotFoundError(f"Архив не найден: {archive_path}")

        if not archive.suffix == '.zip':
            raise ValueError("Файл не является ZIP архивом")

        if extract_to:
            dest = Path(extract_to)
        else:
            dest = archive.parent / archive.stem

        dest.mkdir(exist_ok=True)

        with zipfile.ZipFile(archive, 'r') as zipf:
            zipf.extractall(dest)

        return f"[+] Архив распакован в: {dest.name}"

    @staticmethod
    def extract_tar(archive_path, extract_to=None):
        """Разархивирует TAR архив"""
        archive = Path(archive_path)
        if not archive.exists():
            raise FileNotFoundError(f"Архив не найден: {archive_path}")

        if not (archive.suffix == '.tar' or '.tar' in archive.suffixes):
            raise ValueError("Файл не является TAR архивом")

        if extract_to:
            dest = Path(extract_to)
        else:
            dest = archive.parent / archive.stem

        dest.mkdir(exist_ok=True)

        mode = 'r:gz' if archive.suffix == '.gz' else 'r:bz2' if archive.suffix == '.bz2' else 'r'

        with tarfile.open(archive, mode) as tarf:
            tarf.extractall(dest)

        return f"[+] Архив распакован в: {dest.name}"

    @staticmethod
    def list_archive(archive_path):
        """Показывает содержимое архива"""
        archive = Path(archive_path)
        if not archive.exists():
            raise FileNotFoundError(f"Архив не найден: {archive_path}")

        result = []
        result.append(f"\nСодержимое архива {archive.name}:")
        result.append("=" * 40)

        if archive.suffix == '.zip':
            with zipfile.ZipFile(archive, 'r') as zipf:
                for info in zipf.infolist():
                    size = info.file_size
                    name = info.filename
                    if size < 1024:
                        size_str = f"{size} B"
                    elif size < 1024 * 1024:
                        size_str = f"{size / 1024:.1f} KB"
                    else:
                        size_str = f"{size / (1024 * 1024):.1f} MB"
                    result.append(f"  📄 {name} ({size_str})")
        else:
            with tarfile.open(archive, 'r:*') as tarf:
                for info in tarf.getmembers():
                    size = info.size
                    name = info.name
                    if size < 1024:
                        size_str = f"{size} B"
                    elif size < 1024 * 1024:
                        size_str = f"{size / 1024:.1f} KB"
                    else:
                        size_str = f"{size / (1024 * 1024):.1f} MB"
                    result.append(f"  📄 {name} ({size_str})")

        return '\n'.join(result)