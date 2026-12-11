# Практическая работа — Скриптовые языки, вариант 2

Размер папки. Преподаватель: Ревутская А. А.

## Windows CMD

Распакуйте содержимое архива в `%USERPROFILE%\ScriptLab2`. Откройте CMD и вводите команды по одной.

```cmd
chcp 65001
cd /d "%USERPROFILE%\ScriptLab2"
python --version
git --version
mkdir "Входящие"
echo First>"Входящие\one.txt"
echo Second>"Входящие\two.txt"
python folder_size.py Входящие
echo %errorlevel%
notepad "Отчёт.txt"
python -c "from pathlib import Path; p=Path('Входящие')/'big.bin'; f=p.open('wb'); f.truncate(12*1024*1024); f.close()"
python folder_size.py Входящие
notepad "Отчёт.txt"
python -m unittest -v
```

Если `python` не найден, попробуйте `py -3 --version` и замените `python` на `py -3` во всех командах CMD. При отсутствии Python установите его с python.org, включив PATH; Git доступен на git-scm.com.

## Планировщик

```cmd
python setup_schedule.py
schtasks /query /tn ScriptLab2 /fo LIST /v
```

Задача запускается каждые 5 минут, пока пользователь вошёл в Windows. Если отказано в доступе, откройте CMD от имени администратора под той же учётной записью. На ноутбуке подключите питание; не переводите его в сон. При необходимости в условиях задачи разрешите запуск от батареи. Дождитесь автоматической записи в отчёте, затем:

```cmd
ren "Входящие" "Входящие_temp"
```

Дождитесь следующей автоматической проверки, откройте отчёт и проверьте запись об отсутствующей папке. Восстановите папку и дождитесь следующего запуска:

```cmd
ren "Входящие_temp" "Входящие"
notepad "Отчёт.txt"
```

Для отдельной ручной проверки кода возврата можно выполнить `python folder_size.py Несуществующая` и `echo %errorlevel%` (ожидается 3). Для немедленного запуска самой задачи: `schtasks /run /tn ScriptLab2`. Для удаления задачи после сдачи: `schtasks /delete /tn ScriptLab2 /f`.

## GitHub Actions

Создайте пустой репозиторий `script-lab2` на github.com/new (не добавляйте README и .gitignore на сайте). Подставьте фактическое имя аккаунта в URL. При первом коммите Git может попросить задать имя и email — используйте свои данные или GitHub noreply-адрес.

```cmd
git init
git add .
git commit -m "Variant 2: folder size monitor"
git branch -M main
git remote add origin https://github.com/YOUR_LOGIN/script-lab2.git
git push -u origin main
```

Авторизуйтесь, если Git попросит. В разделе Actions убедитесь, что проверка прошла. Намеренно измените порог с 10 до 100 МБ:

```cmd
python -c "from pathlib import Path; p=Path('folder_size.py'); s=p.read_text(encoding='utf-8'); p.write_text(s.replace('LIMIT_BYTES = 10 * 1024 * 1024', 'LIMIT_BYTES = 100 * 1024 * 1024'), encoding='utf-8')"
python -m unittest -v
git add folder_size.py
git commit -m "Intentional test failure"
git push
```

После появления красного крестика в Actions отмените последний коммит (он должен быть именно коммитом с намеренной ошибкой):

```cmd
git revert --no-edit HEAD
python -m unittest -v
git push
```

Убедитесь, что следующая проверка зелёная. Учебная папка, отчёт и состояние не отправляются в GitHub благодаря .gitignore.

## Что показать преподавателю

- Код folder_size.py и test_folder_size.py.
- CMD: 7 тестов, OK; отдельно FAILED после намеренной ошибки.
- Настройки задачи ScriptLab2 с интервалом 5 минут.
- Настоящий Отчёт.txt с автоматическими записями, превышением 10 МБ и отсутствием папки.
- GitHub Actions: зелёная, красная и снова зелёная проверки.

Считаются только обычные файлы непосредственно внутри папки (без подпапок и имён, начинающихся с точки). 1 КБ = 1024 байта, 1 МБ = 1024 КБ. Никакие пользовательские файлы скрипт не удаляет и не переносит. Сторонние Python-библиотеки не нужны.
