# CatLauncher

Простой Minecraft launcher-проект на Python.

## Возможности
- запуск клиента Minecraft из выбранного JAR файла;
- выбор Java, папки игры и никнейма;
- настройка памяти, разрешения окна и сервера;
- простой графический интерфейс на Tkinter.

## Как собрать CatLauncher.exe через GitHub Actions (рекомендуется)

Сборка выполняется на Windows-сервере GitHub — устанавливать Python на своём компьютере не нужно.

1. Открой вкладку [Actions](https://github.com/saveliyb703/CatLauncher/actions).
2. Выбери workflow **Build CatLauncher EXE**.
3. Нажми **Run workflow**, выбери ветку `main` и подтверди запуск.
4. Дождись завершения сборки с зелёной галочкой.
5. Открой завершённый запуск и внизу страницы скачай артефакт **CatLauncher-Windows**.
6. Распакуй ZIP-архив. Внутри будет `CatLauncher.exe`.

При каждом push в ветку `main` или `master` workflow также запускается автоматически.

## Локальная сборка EXE на Windows

Если установлен Python 3.11:

```powershell
python -m pip install --upgrade pip pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name CatLauncher --paths . build_entry.py
```

Готовый файл появится здесь:

```
dist/CatLauncher.exe
```

## Установка через свой installer

```bash
python installer.py --target C:\\CatLauncher
```

Это Windows-версия установщика. Он создаёт папку с готовой точкой запуска `run_catlauncher.bat`.

После запуска в целевой папке появятся:
- `run_catlauncher.bat` для Windows;
- `run_catlauncher.py` для запуска из Python.

## Запуск из исходного кода

```bash
python -m catlauncher
```

## Тесты

```bash
pytest -q
```

## Примечание

Это базовый launcher для локального запуска клиента. Для полноценной установки Minecraft-версий и модов потребуется отдельный механизм загрузки ресурсов и библиотеки вроде minecraft-launcher-lib.
