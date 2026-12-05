"""
Cat AutoBhop — внешний помощник для ручного bunny hop в CS2.

F6: включить/выключить.
Удерживай SPACE: повторять нажатия прыжка.
F7: выход.

Не внедряется в CS2 и не меняет игровые файлы.
Использование макросов может противоречить правилам отдельных серверов.
"""

import threading
import time

import keyboard

INTERVAL = 0.035  # Интервал между нажатиями; настрой при необходимости.

enabled = False
stop_event = threading.Event()


def toggle():
    global enabled
    enabled = not enabled
    print(f"\n[Cat AutoBhop] {'ВКЛЮЧЕН' if enabled else 'ВЫКЛЮЧЕН'}")


def bhop_loop():
    while not stop_event.is_set():
        if enabled and keyboard.is_pressed("space"):
            keyboard.press_and_release("space")
            time.sleep(INTERVAL)
        else:
            time.sleep(0.005)


def main():
    print("=" * 36)
    print("          CAT AUTO BHOP")
    print("=" * 36)
    print("F6 — включить / выключить")
    print("Удерживай SPACE — прыгать")
    print("F7 — выход")
    print("Запускай игру и используй на свой риск.\n")

    keyboard.add_hotkey("f6", toggle)
    worker = threading.Thread(target=bhop_loop, daemon=True)
    worker.start()

    try:
        keyboard.wait("f7")
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        worker.join(timeout=1)
        keyboard.unhook_all()
        print("\n[Cat AutoBhop] Программа завершена.")


if __name__ == "__main__":
    main()
