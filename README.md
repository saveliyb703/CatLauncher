# CatLauncher

CatLauncher — лаунчер Minecraft Java Edition для Windows.

## Возможности

- каталог официальных версий Minecraft от Mojang;
- фильтры: релизы, снапшоты, Beta и Alpha;
- поиск по номеру версии;
- установка выбранной версии и необходимых игровых файлов;
- отображение уже установленных версий;
- графический интерфейс в тёмном стиле.

## Сборка CatLauncher.exe через GitHub Actions

1. Открой [Actions](https://github.com/saveliyb703/CatLauncher/actions).
2. Выбери **Build CatLauncher EXE**.
3. Нажми **Run workflow** и выбери ветку `main`.
4. Дождись зелёной галочки.
5. Открой запуск workflow и скачай артефакт **CatLauncher-Windows**.
6. Распакуй ZIP — внутри будет `CatLauncher.exe`.

После каждого push в `main` или `master` сборка запускается автоматически.

## Локальная сборка на Windows

Требуется Python 3.11 или новее:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name CatLauncher --paths . --collect-all minecraft_launcher_lib build_entry.py
```

Файл появится в `dist/CatLauncher.exe`.

## Важно

Сейчас CatLauncher умеет получать каталог и устанавливать официальные версии Minecraft. Запуск установленной игры требует следующего этапа — безопасной авторизации Microsoft и проверки лицензии Minecraft. Кнопка запуска пока отключена; лаунчер не использует тестовые или обходные аккаунты.

## Библиотеки

- [minecraft-launcher-lib](https://minecraft-launcher-lib.readthedocs.io/) — каталог, загрузка и установка игровых файлов.
