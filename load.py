"""Нагрузка для Задания 5 (запускается в отдельном окне параллельно с monitor.py).
Фаза 1: одно ядро CPU (аналог python -c "while True: pass").
Фаза 2: память ~2 ГБ (аналог bytearray(2 * 1024**3)).
Фаза 3: память ~4,5 ГБ (меньше половины ОЗУ 15,3 ГБ), чтобы проверить порог RAM 80 %."""
import time


def cpu_phase(seconds):
    t = time.time()
    while time.time() - t < seconds:
        pass


def ram_phase(gb, seconds):
    a = bytearray(b"1") * int(gb * 1024**3)   # память реально заполняется
    time.sleep(seconds)
    del a


print(time.strftime("%H:%M:%S"), "Фаза 1: нагрузка на одно ядро CPU, 12 с")
cpu_phase(12)
print(time.strftime("%H:%M:%S"), "Фаза 2: выделено ~2 ГБ памяти, 12 с")
ram_phase(2, 12)
print(time.strftime("%H:%M:%S"), "Фаза 3: выделено ~4,5 ГБ памяти, 12 с")
ram_phase(4.5, 12)
print(time.strftime("%H:%M:%S"), "Нагрузка снята")
