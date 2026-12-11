from datetime import datetime
from pathlib import Path
import json
import sys

BASE_DIR = Path(__file__).resolve().parent
REPORT_PATH = BASE_DIR / 'Отчёт.txt'
STATE_PATH = BASE_DIR / 'previous_size.json'
LIMIT_BYTES = 100 * 1024 * 1024


def format_size(size):
    if size < 1024:
        return f'{size} байт'
    if size < 1024 * 1024:
        return f'{size / 1024:.1f}'.replace('.', ',') + ' КБ'
    return f'{size / (1024 * 1024):.1f}'.replace('.', ',') + ' МБ'


def append_report(folder, lines):
    stamp = datetime.now().strftime('%d.%m.%Y %H:%M')
    with REPORT_PATH.open('a', encoding='utf-8') as report:
        report.write(f'{stamp} — папка «{folder.name}»\n')
        report.write('\n'.join(lines) + '\n\n')


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print('Укажите одну папку: python folder_size.py Входящие')
        return 2
    folder = (BASE_DIR / args[0]).resolve()
    try:
        if not folder.is_dir():
            append_report(folder, ['Папка не найдена. Проверьте её название.'])
            return 3

        files = [p for p in folder.iterdir()
                 if not p.name.startswith('.') and p.is_file()]
        total = sum(p.stat().st_size for p in files)
        state = json.loads(STATE_PATH.read_text(encoding='utf-8')) if STATE_PATH.exists() else {}
        if not isinstance(state, dict):
            raise ValueError('Некорректный файл предыдущего размера')
        previous = state.get(str(folder))
        lines = [f'Файлов: {len(files)}, занимают {format_size(total)}.']
        if previous is None:
            lines.append('Первая проверка.')
        elif total > previous:
            lines.append(f'С прошлой проверки папка выросла на {format_size(total - previous)}.')
        elif total < previous:
            lines.append(f'С прошлой проверки папка уменьшилась на {format_size(previous - total)}.')
        else:
            lines.append('С прошлой проверки размер не изменился.')
        if total > LIMIT_BYTES:
            lines.append('Внимание: папка больше 10 МБ, пора навести порядок.')
        append_report(folder, lines)
        state[str(folder)] = total
        temporary = STATE_PATH.with_suffix('.tmp')
        temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
        temporary.replace(STATE_PATH)
        return 0
    except (OSError, ValueError, TypeError):
        message = 'Не удалось проверить папку или сохранить результат. Проверьте права доступа и служебные файлы.'
        try:
            append_report(folder, [message])
        except OSError:
            print(message)
        return 1


if __name__ == '__main__':
    sys.exit(main())
