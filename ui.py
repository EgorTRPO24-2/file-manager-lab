"""
Псевдографический интерфейс
Стиль Far Manager / Midnight Commander
"""

import os
import config
from pathlib import Path


class PseudoGraphicUI:
    """Класс для отображения псевдографического интерфейса"""

    def __init__(self, file_manager):
        self.fm = file_manager
        self.selected = 0
        self.scroll = 0
        self.height = 20  # Высота для отображения

    def draw_header(self):
        """Рисует верхнюю панель"""
        width = 80
        header = []
        header.append(
            config.SYMBOLS['corner_tl'] + config.SYMBOLS['border_h'] * (width - 2) + config.SYMBOLS['corner_tr'])

        title = " ФАЙЛОВЫЙ МЕНЕДЖЕР v2.0 "
        title_pos = (width - len(title)) // 2
        line = config.SYMBOLS['border_v']
        line += " " * title_pos + title + " " * (width - title_pos - len(title) - 1)
        line += config.SYMBOLS['border_v']
        header.append(line)

        header.append(config.SYMBOLS['branch'] + config.SYMBOLS['border_h'] * (width - 2) + config.SYMBOLS['branch'])

        # Информация о текущем пути
        current = self.fm.get_relative_path()
        path_text = f" {config.SYMBOLS['folder']} {current} "
        line = config.SYMBOLS['border_v'] + path_text
        line += " " * (width - len(path_text) - 1) + config.SYMBOLS['border_v']
        header.append(line)

        header.append(config.SYMBOLS['branch'] + config.SYMBOLS['border_h'] * (width - 2) + config.SYMBOLS['branch'])

        return '\n'.join(header)

    def draw_items(self, items):
        """Рисует список файлов и папок"""
        width = 78
        lines = []

        # Определяем диапазон отображения
        start = self.scroll
        end = min(start + self.height, len(items))

        for i in range(start, end):
            item = items[i]

            # Выбор элемента
            prefix = "→ " if i == self.selected else "  "

            # Иконка
            icon = config.SYMBOLS['folder'] if item['type'] == 'DIR' else config.SYMBOLS['file']

            # Имя
            name = item['name']
            if item['type'] == 'DIR':
                name += '/'

            # Размер
            if item['type'] == 'FILE':
                size = self._format_size(item['size'])
                size_str = f"({size})"
            else:
                size_str = ""

            # Формируем строку
            line = config.SYMBOLS['border_v'] + prefix + icon + " " + name
            if len(line) < width - len(size_str) - 2:
                line = line.ljust(width - len(size_str) - 2)
            line += size_str + " " + config.SYMBOLS['border_v']

            lines.append(line)

        # Заполняем пустые строки
        while len(lines) < self.height:
            lines.append(config.SYMBOLS['border_v'] + " " * (width - 1) + config.SYMBOLS['border_v'])

        return '\n'.join(lines)

    def draw_footer(self):
        """Рисует нижнюю панель с подсказками"""
        width = 80
        footer = []

        footer.append(config.SYMBOLS['branch'] + config.SYMBOLS['border_h'] * (width - 2) + config.SYMBOLS['branch'])

        # Горячие клавиши
        hints = [
            "F1:Help", "F2:Copy", "F3:View", "F4:Edit",
            "F5:Move", "F6:Rename", "F7:MkDir", "F8:Delete",
            "Esc:Exit", "↑↓:Select", "Enter:Open"
        ]

        hint_line = config.SYMBOLS['border_v']
        for i, hint in enumerate(hints):
            if i > 0:
                hint_line += " │ "
            hint_line += hint
        hint_line += " " * (width - len(hint_line) - 1) + config.SYMBOLS['border_v']
        footer.append(hint_line)

        footer.append(
            config.SYMBOLS['corner_bl'] + config.SYMBOLS['border_h'] * (width - 2) + config.SYMBOLS['corner_br'])

        return '\n'.join(footer)

    def _format_size(self, size):
        """Форматирует размер"""
        if size < 1024:
            return f"{size}B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.0f}K"
        elif size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.1f}M"
        else:
            return f"{size / (1024 * 1024 * 1024):.2f}G"

    def render(self):
        """Отрисовывает полный интерфейс"""
        os.system(config.CLEAR_COMMAND)

        items = self.fm.list_dir()

        # Корректируем выбранный элемент
        if self.selected >= len(items):
            self.selected = len(items) - 1 if items else 0
        if self.selected < 0:
            self.selected = 0

        # Корректируем скролл
        if self.selected < self.scroll:
            self.scroll = self.selected
        elif self.selected >= self.scroll + self.height:
            self.scroll = self.selected - self.height + 1

        print(self.draw_header())
        print(self.draw_items(items))
        print(self.draw_footer())

    def handle_input(self):
        """Обрабатывает ввод в псевдографическом режиме"""
        import sys
        import tty
        import termios

        if os.name == 'nt':  # Windows
            return self._handle_input_windows()
        else:  # Unix
            return self._handle_input_unix()

    def _handle_input_unix(self):
        """Unix версия обработки ввода"""
        import sys
        import tty
        import termios

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)

            if ch == '\x1b':  # Escape sequence
                ch2 = sys.stdin.read(1)
                if ch2 == '[':
                    ch3 = sys.stdin.read(1)
                    if ch3 == 'A':  # Up
                        return 'up'
                    elif ch3 == 'B':  # Down
                        return 'down'
                    elif ch3 == 'C':  # Right
                        return 'right'
                    elif ch3 == 'D':  # Left
                        return 'left'
                    elif ch3 == 'H':  # Home
                        return 'home'
                    elif ch3 == 'F':  # End
                        return 'end'
            elif ch == '\n' or ch == '\r':
                return 'enter'
            elif ch == '\x7f' or ch == '\x08':
                return 'backspace'
            elif ch == '\t':
                return 'tab'
            elif ch == '\x1b':
                return 'esc'
            else:
                return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def _handle_input_windows(self):
        """Windows версия обработки ввода"""
        import msvcrt

        ch = msvcrt.getch()

        if ch == b'\xe0':  # Special keys
            ch = msvcrt.getch()
            if ch == b'H':  # Up
                return 'up'
            elif ch == b'P':  # Down
                return 'down'
            elif ch == b'M':  # Right
                return 'right'
            elif ch == b'K':  # Left
                return 'left'
            elif ch == b'G':  # Home
                return 'home'
            elif ch == b'O':  # End
                return 'end'
        elif ch == b'\r':  # Enter
            return 'enter'
        elif ch == b'\x08':  # Backspace
            return 'backspace'
        elif ch == b'\t':  # Tab
            return 'tab'
        elif ch == b'\x1b':  # Escape
            return 'esc'
        else:
            try:
                return ch.decode('ascii')
            except:
                return None