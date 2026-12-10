# CatLauncher — Rust Edition

Нативный лаунчер Minecraft Java Edition для Windows 10/11, написанный на Rust.

## Уже реализовано
- Нативное окно на egui/eframe, без Python и Tkinter.
- Загрузка официального каталога Mojang.
- Поиск и фильтры Release, Snapshot, Beta и Alpha.
- Выбор версии и загрузка её JSON-метаданных и клиентского JAR в `.minecraft/versions`.
- Сборка Windows EXE через GitHub Actions.

## Сборка EXE
1. Открой вкладку **Actions**.
2. Запусти **Build CatLauncher (Rust)** или дождись автоматической сборки.
3. Открой успешный запуск workflow.
4. Скачай артефакт **CatLauncher-Windows** — внутри будет `catlauncher.exe`.

Локальная сборка при установленном Rust:
```powershell
cargo build --release
```
Результат: `target/release/catlauncher.exe`.

## Что ещё не готово
Это первый этап переноса, а не готовый игровой лаунчер: текущая установка загружает метаданные и клиентский JAR, но пока не устанавливает все библиотеки, natives и assets. Запуск игры и авторизация Microsoft также ещё не реализованы. Не вводи пароль Microsoft в сторонних формах.

AutoBhop и игровые читы не входят в CatLauncher.
