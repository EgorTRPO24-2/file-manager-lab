"""
Главный файл программы
"""

import sys
import config
from commands import CommandHandler


def print_header():
    """Печатает заголовок"""
    print("\n" + "=" * 60)
    print(" " * 12 + "ФАЙЛОВЫЙ МЕНЕДЖЕР v2.0")
    print("=" * 60)
    print(f" Рабочая папка: {config.BASE_DIR / config.WORK_DIR}")
    print(" Доп. функции: Многопользовательский режим | Архивация | Псевдографика")
    print(" Введите 'help' для списка команд")
    print("=" * 60 + "\n")


def main():
    """Основной цикл"""
    handler = CommandHandler()
    print_header()

    # Проверяем наличие пользователей
    print("[*] Для работы с многопользовательским режимом используйте:")
    print("    register <имя> <пароль> - регистрация")
    print("    login <имя> <пароль> - вход")
    print()

    while True:
        try:
            # Определяем приглашение
            if handler.user_manager.current_user:
                prompt = f"\n[{handler.user_manager.current_user}@{handler.fm.get_relative_path()}] > "
            else:
                prompt = f"\n[guest@{handler.fm.get_relative_path()}] > "

            command = input(prompt).strip()

            if command.lower() == 'exit':
                print("\nДо свидания!")
                break

            result = handler.execute(command)
            if result:
                print(result)

        except KeyboardInterrupt:
            print("\n\nДля выхода введите 'exit'")
            continue
        except EOFError:
            print("\nДо свидания!")
            break
        except Exception as e:
            print(f"\n[!] Ошибка: {e}")


if __name__ == "__main__":
    main()