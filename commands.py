"""
Обработчик команд
"""

import os
import sys
import config
from manager import FileManager
from users import UserManager
from ui import PseudoGraphicUI


class CommandHandler:
    """Класс для работы с командами"""

    def __init__(self):
        self.user_manager = UserManager()
        self.fm = FileManager(self.user_manager)
        self.ui = None
        self.commands = {
            'help': self.cmd_help,
            'ls': self.cmd_ls,
            'dir': self.cmd_ls,
            'cd': self.cmd_cd,
            'pwd': self.cmd_pwd,
            'mkdir': self.cmd_mkdir,
            'rmdir': self.cmd_rmdir,
            'touch': self.cmd_touch,
            'cat': self.cmd_cat,
            'write': self.cmd_write,
            'rm': self.cmd_rm,
            'copy': self.cmd_copy,
            'move': self.cmd_move,
            'rename': self.cmd_rename,
            'info': self.cmd_info,
            'tree': self.cmd_tree,
            'find': self.cmd_find,
            'clear': self.cmd_clear,
            'cls': self.cmd_clear,
            # Новые команды
            'register': self.cmd_register,
            'login': self.cmd_login,
            'logout': self.cmd_logout,
            'quota': self.cmd_quota,
            'zip': self.cmd_zip,
            'unzip': self.cmd_unzip,
            'tar': self.cmd_tar,
            'untar': self.cmd_untar,
            'archive': self.cmd_archive,
            'ui': self.cmd_ui,
            'far': self.cmd_ui,
        }

    def execute(self, line):
        """Выполняет команду"""
        if not line.strip():
            return None

        parts = line.strip().split()
        cmd = parts[0].lower()
        args = parts[1:]

        if cmd in self.commands:
            try:
                return self.commands[cmd](args)
            except Exception as e:
                return f"Ошибка: {e}"
        else:
            return f"Неизвестная команда: {cmd}. Введите 'help'"

    # ============ ОСНОВНЫЕ КОМАНДЫ ============

    def cmd_help(self, args):
        """Помощь"""
        help_text = """
╔══════════════════════════════════════════════════════════════════╗
║              ФАЙЛОВЫЙ МЕНЕДЖЕР v2.0 (с доп. функциями)          ║
╚══════════════════════════════════════════════════════════════════╝

ОСНОВНЫЕ КОМАНДЫ:
────────────────────────────────────────────────────────────────────
  help              - показать справку
  ls [путь]         - показать содержимое
  cd <путь>         - перейти в папку
  pwd               - показать текущий путь
  mkdir <имя>       - создать папку
  rmdir <имя> [-f]  - удалить папку
  touch <имя>       - создать файл
  cat <файл>        - показать файл
  write <файл>      - записать в файл
  rm <файл>         - удалить файл
  copy <src> <dst>  - копировать
  move <src> <dst>  - переместить
  rename <old> <new>- переименовать
  info <имя>        - информация
  tree [путь]       - дерево папок
  find <шаблон>     - поиск файлов
  clear             - очистить экран

МНОГОПОЛЬЗОВАТЕЛЬСКИЙ РЕЖИМ:
────────────────────────────────────────────────────────────────────
  register <user> <pass>  - регистрация
  login <user> <pass>     - вход
  logout                  - выход
  quota                   - информация о квоте

АРХИВАЦИЯ:
────────────────────────────────────────────────────────────────────
  zip <источник> <имя>    - создать ZIP архив
  unzip <архив> [папка]   - распаковать ZIP
  tar <источник> <имя> [gz|bz2] - создать TAR архив
  untar <архив> [папка]   - распаковать TAR
  archive <архив>         - показать содержимое архива

ПСЕВДОГРАФИЧЕСКИЙ ИНТЕРФЕЙС:
────────────────────────────────────────────────────────────────────
  ui / far                - запустить интерфейс в стиле Far Manager

ПРИМЕРЫ:
────────────────────────────────────────────────────────────────────
  register john 12345     - регистрация пользователя
  login john 12345        - вход
  zip myfolder backup     - создать backup.zip из myfolder
  unzip backup.zip        - распаковать архив
  quota                   - посмотреть использование места
  ui                      - запустить графический интерфейс

В графическом интерфейсе:
  ↑↓ - навигация, Enter - открыть, Backspace - назад, Esc - выход
"""
        return help_text

    def cmd_ls(self, args):
        """Показывает содержимое"""
        path = args[0] if args else None
        items = self.fm.list_dir(path)

        if not items:
            return "Папка пуста"

        # Считаем статистику
        dirs = [i for i in items if i['type'] == 'DIR']
        files = [i for i in items if i['type'] == 'FILE']

        result = []
        result.append(f"\n📁 Папок: {len(dirs)} | 📄 Файлов: {len(files)}")
        result.append("-" * 50)

        # Сначала папки, потом файлы
        for item in dirs:
            result.append(f"  📁 {item['name']}/")

        for item in files:
            size = self.fm._format_size(item['size'])
            result.append(f"  📄 {item['name']} ({size})")

        result.append("-" * 50)
        return '\n'.join(result)

    def cmd_cd(self, args):
        """Смена папки"""
        if not args:
            return "Укажите путь"
        return self.fm.cd(args[0])

    def cmd_pwd(self, args):
        """Текущий путь"""
        return f"Текущий путь: {self.fm.get_relative_path()}"

    def cmd_mkdir(self, args):
        """Создание папки"""
        if not args:
            return "Укажите имя папки"
        return self.fm.mkdir(args[0])

    def cmd_rmdir(self, args):
        """Удаление папки"""
        if not args:
            return "Укажите имя папки"

        force = '-f' in args
        name = args[0] if args[0] != '-f' else args[1] if len(args) > 1 else None

        if not name:
            return "Укажите имя папки"

        return self.fm.rmdir(name, force)

    def cmd_touch(self, args):
        """Создание файла"""
        if not args:
            return "Укажите имя файла"
        return self.fm.touch(args[0])

    def cmd_cat(self, args):
        """Чтение файла"""
        if not args:
            return "Укажите имя файла"
        return self.fm.read_file(args[0])

    def cmd_write(self, args):
        """Запись в файл"""
        if not args:
            return "Укажите имя файла"

        filename = args[0]
        append = '-a' in args

        print("\n[!] Введите текст (для завершения введите пустую строку):")
        print("[!] Для отмены введите 'CANCEL'")
        print("-" * 40)

        lines = []
        while True:
            try:
                line = input()
                if line == '':
                    break
                if line == 'CANCEL':
                    return "Отменено"
                lines.append(line)
            except KeyboardInterrupt:
                return "\nОтменено"

        if not lines:
            return "Ничего не записано"

        content = '\n'.join(lines)
        return self.fm.write_file(filename, content, append)

    def cmd_rm(self, args):
        """Удаление файла"""
        if not args:
            return "Укажите имя файла"
        return self.fm.delete_file(args[0])

    def cmd_copy(self, args):
        """Копирование"""
        if len(args) < 2:
            return "Использование: copy <источник> <назначение>"
        return self.fm.copy(args[0], args[1])

    def cmd_move(self, args):
        """Перемещение"""
        if len(args) < 2:
            return "Использование: move <источник> <назначение>"
        return self.fm.move(args[0], args[1])

    def cmd_rename(self, args):
        """Переименование"""
        if len(args) < 2:
            return "Использование: rename <старое_имя> <новое_имя>"
        return self.fm.rename(args[0], args[1])

    def cmd_info(self, args):
        """Информация"""
        if not args:
            return "Укажите имя файла/папки"
        return self.fm.get_info(args[0])

    def cmd_tree(self, args):
        """Дерево папок"""
        path = args[0] if args else None
        lines = self.fm.get_tree(path)
        return '\n'.join(lines)

    def cmd_find(self, args):
        """Поиск"""
        if not args:
            return "Укажите шаблон поиска (например: *.txt)"

        results = self.fm.search(args[0])

        if not results:
            return "Ничего не найдено"

        result = [f"\nНайдено {len(results)} файлов:"]
        result.append("-" * 40)
        for r in results[:50]:  # Показываем первые 50
            result.append(f"  📄 {r}")

        if len(results) > 50:
            result.append(f"\n... и еще {len(results) - 50} файлов")

        return '\n'.join(result)

    def cmd_clear(self, args):
        """Очистка экрана"""
        os.system(config.CLEAR_COMMAND)
        return ""

    # ============ МНОГОПОЛЬЗОВАТЕЛЬСКИЙ РЕЖИМ ============

    def cmd_register(self, args):
        """Регистрация пользователя"""
        if len(args) < 2:
            return "Использование: register <username> <password>"

        username = args[0]
        password = args[1]
        success, msg = self.user_manager.register(username, password)
        return msg

    def cmd_login(self, args):
        """Вход пользователя"""
        if len(args) < 2:
            return "Использование: login <username> <password>"

        username = args[0]
        password = args[1]
        success, msg = self.user_manager.login(username, password)

        if success:
            # Обновляем файловый менеджер для пользователя
            self.fm = FileManager(self.user_manager)
            user_dir = self.user_manager.get_user_dir()
            if user_dir:
                self.fm.current = user_dir

        return msg

    def cmd_logout(self, args):
        """Выход пользователя"""
        msg = self.user_manager.logout()
        self.fm = FileManager(self.user_manager)
        return msg

    def cmd_quota(self, args):
        """Показывает информацию о квоте"""
        info = self.fm.get_quota_info()
        if not info:
            return "Вы не авторизованы или квота не настроена"

        result = []
        result.append("\n" + "=" * 40)
        result.append("ИНФОРМАЦИЯ О КВОТЕ")
        result.append("=" * 40)
        result.append(f"Использовано: {self.fm._format_size(info['used'])}")
        result.append(f"Всего: {self.fm._format_size(info['quota'])}")
        result.append(f"Свободно: {self.fm._format_size(info['free'])}")
        result.append(f"Заполнено: {info['percent']:.1f}%")

        # Визуальная шкала
        bar_length = 30
        filled = int(bar_length * info['percent'] / 100)
        bar = "█" * filled + "░" * (bar_length - filled)
        result.append(f"\n[{bar}]")
        result.append("=" * 40)

        return '\n'.join(result)

    # ============ АРХИВАЦИЯ ============

    def cmd_zip(self, args):
        """Создание ZIP архива"""
        if len(args) < 2:
            return "Использование: zip <источник> <имя_архива>"

        return self.fm.create_archive(args[0], args[1], 'zip')

    def cmd_unzip(self, args):
        """Распаковка ZIP архива"""
        if len(args) < 1:
            return "Использование: unzip <архив> [папка]"

        dest = args[1] if len(args) > 1 else None
        return self.fm.extract_archive(args[0], dest)

    def cmd_tar(self, args):
        """Создание TAR архива"""
        if len(args) < 2:
            return "Использование: tar <источник> <имя_архива> [gz|bz2]"

        compression = args[2] if len(args) > 2 else 'gz'
        return self.fm.create_archive(args[0], args[1], compression)

    def cmd_untar(self, args):
        """Распаковка TAR архива"""
        if len(args) < 1:
            return "Использование: untar <архив> [папка]"

        dest = args[1] if len(args) > 1 else None
        return self.fm.extract_archive(args[0], dest)

    def cmd_archive(self, args):
        """Показывает содержимое архива"""
        if len(args) < 1:
            return "Использование: archive <архив>"

        return self.fm.list_archive(args[0])

    # ============ ПСЕВДОГРАФИЧЕСКИЙ ИНТЕРФЕЙС ============

    def cmd_ui(self, args):
        """Запускает псевдографический интерфейс"""
        self.ui = PseudoGraphicUI(self.fm)
        return self.run_ui()

    def run_ui(self):
        """Запускает интерфейс в стиле Far Manager"""
        import sys

        while True:
            try:
                self.ui.render()

                # Получаем ввод
                if os.name == 'nt':  # Windows
                    import msvcrt
                    key = msvcrt.getch()
                    if key == b'\xe0':
                        key = msvcrt.getch()
                        if key == b'H':  # Up
                            self.ui.selected -= 1
                        elif key == b'P':  # Down
                            self.ui.selected += 1
                        elif key == b'M':  # Right
                            self.ui.selected += 10
                        elif key == b'K':  # Left
                            self.ui.selected -= 10
                        elif key == b'\r':  # Enter
                            items = self.fm.list_dir()
                            if items and 0 <= self.ui.selected < len(items):
                                selected = items[self.ui.selected]
                                if selected['type'] == 'DIR':
                                    self.fm.cd(selected['name'])
                                    self.ui.selected = 0
                                    self.ui.scroll = 0
                    elif key == b'\r':  # Enter
                        items = self.fm.list_dir()
                        if items and 0 <= self.ui.selected < len(items):
                            selected = items[self.ui.selected]
                            if selected['type'] == 'DIR':
                                self.fm.cd(selected['name'])
                                self.ui.selected = 0
                                self.ui.scroll = 0
                    elif key == b'\x1b':  # Esc
                        break
                    elif key == b'\x08':  # Backspace
                        self.fm.cd('..')
                        self.ui.selected = 0
                        self.ui.scroll = 0
                    elif key == b'\t':  # Tab
                        self.cmd_help([])
                        input("\nНажмите Enter для продолжения...")
                else:
                    # Unix/Linux/Mac
                    import tty
                    import termios

                    fd = sys.stdin.fileno()
                    old = termios.tcgetattr(fd)
                    try:
                        tty.setraw(fd)
                        ch = sys.stdin.read(1)
                        if ch == '\x1b':
                            ch2 = sys.stdin.read(1)
                            if ch2 == '[':
                                ch3 = sys.stdin.read(1)
                                if ch3 == 'A':
                                    self.ui.selected -= 1
                                elif ch3 == 'B':
                                    self.ui.selected += 1
                                elif ch3 == 'C':
                                    self.ui.selected += 10
                                elif ch3 == 'D':
                                    self.ui.selected -= 10
                            elif ch2 == '\x1b':
                                break
                        elif ch == '\n' or ch == '\r':
                            items = self.fm.list_dir()
                            if items and 0 <= self.ui.selected < len(items):
                                selected = items[self.ui.selected]
                                if selected['type'] == 'DIR':
                                    self.fm.cd(selected['name'])
                                    self.ui.selected = 0
                                    self.ui.scroll = 0
                        elif ch == '\x7f':
                            self.fm.cd('..')
                            self.ui.selected = 0
                            self.ui.scroll = 0
                        elif ch == '\t':
                            self.cmd_help([])
                            input("\nНажмите Enter для продолжения...")
                    finally:
                        termios.tcsetattr(fd, termios.TCSADRAIN, old)

                # Корректируем выбранный элемент
                items = self.fm.list_dir()
                if self.ui.selected < 0:
                    self.ui.selected = 0
                if items and self.ui.selected >= len(items):
                    self.ui.selected = len(items) - 1

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"\nОшибка: {e}")
                input("Нажмите Enter...")

        return "Выход из графического режима"