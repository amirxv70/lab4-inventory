# ЛР4. Автоматическая инвентаризация и мониторинг ресурсов компьютера

**Студент:** Ашим Амир Адилетович, группа СР 16:30
**Вариант:** 3 (INTERVAL = 3 с, SAMPLES = 15, пороги CPU / RAM / DISK = 80 / 80 / 85 %, дополнительная метрика: отправлено по сети, МБ)

Упрощённый агент инвентаризации (аналог GLPI / OCS Inventory / Zabbix Agent) на Python и библиотеке `psutil`.

## Файлы

| Файл | Назначение |
|---|---|
| `inventory.py` | собирает технический паспорт компьютера (система, CPU, RAM, диски, сеть), анализирует его по правилам и сохраняет в `passport_<имя>.json` |
| `monitor.py` | мониторинг CPU, RAM, диска и отправленного по сети трафика, проверка порогов, журнал `monitor_log.csv`, итоговая статистика |
| `load.py` | вспомогательный генератор нагрузки для задания 5 (одно ядро CPU, затем 2 ГБ и 4,5 ГБ памяти) |
| `passport_amir-tuf.json` | паспорт компьютера автора |
| `monitor_log.csv` | журнал мониторинга во время эксперимента с нагрузкой |

## Запуск (Windows)

```
cd lab4-inventory
python -m venv venv
venv\Scripts\activate
pip install psutil
python inventory.py
python monitor.py
```

Эксперимент с нагрузкой: запустить `python monitor.py`, а в другом окне `python load.py`
(или команды из методички `python -c "while True: pass"` и `python -c "a = bytearray(2 * 1024**3); input()"`).

## Пример вывода

`inventory.py` (фрагмент):

```
"cpu": {
  "model": "AMD64 Family 25 Model 124 Stepping 0, AuthenticAMD",
  "physical_cores": 6,
  "logical_cores": 12,
  "max_freq_mhz": 3201,
  "load_percent": 11.4
},
"memory": { "total_gb": 15.3, "used_percent": 52.7, "available_gb": 7.2 },
...
"recommendations": [
  "Интерфейс «Ethernet» имеет адрес APIPA 169.254.199.241: нет связи с DHCP, ..."
]
Паспорт сохранён в файл passport_amir-tuf.json
```

`monitor.py` под нагрузкой:

```
15:33:58 CPU  23.3% RAM  67.2% DISK  79.7% SENT     11.2 МБ
15:34:10 CPU  25.0% RAM  82.6% DISK  79.7% SENT     11.2 МБ <-- ВНИМАНИЕ: RAM = 82.6% (порог 80%)

Итоги мониторинга:
Метрика      Среднее  Максимум   Минимум
CPU             20.1      25.0      13.5
RAM             65.1      82.6      53.2
DISK            79.7      79.7      79.7
SENT_MB         11.2      11.3      11.1
Отправлено по сети за время мониторинга: 0.2 МБ
```
