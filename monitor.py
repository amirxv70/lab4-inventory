"""ЛР1. Мониторинг нагрузки с порогами и журналом в CSV.
Вариант 3: INTERVAL = 3 с, SAMPLES = 15, пороги CPU/RAM/DISK = 80/80/85 %,
дополнительная метрика: отправлено по сети, МБ (net_io_counters().bytes_sent)."""
import csv
import time
from datetime import datetime

import psutil

INTERVAL = 3      # секунд между замерами
SAMPLES = 15      # количество замеров
THRESHOLDS = {"cpu": 80, "ram": 80, "disk": 85}
LOG_FILE = "monitor_log.csv"
METRICS = ["cpu", "ram", "disk", "sent_mb"]


def take_sample():
    return {
        "time": datetime.now().strftime("%H:%M:%S"),
        "cpu": psutil.cpu_percent(interval=None),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage("/").percent,
        # дополнительная метрика варианта 3: отправлено по сети с момента загрузки, МБ
        "sent_mb": round(psutil.net_io_counters().bytes_sent / 1024**2, 1),
    }


def check_alerts(sample):
    alerts = []
    for metric, limit in THRESHOLDS.items():
        if sample[metric] >= limit:
            alerts.append(f"{metric.upper()} = {sample[metric]}% (порог {limit}%)")
    return alerts


def print_stats(samples):
    """Задание 4: среднее, максимум и минимум по каждой метрике."""
    print("\nИтоги мониторинга:")
    print(f"{'Метрика':<10}{'Среднее':>10}{'Максимум':>10}{'Минимум':>10}")
    for m in METRICS:
        vals = [s[m] for s in samples]
        print(f"{m.upper():<10}{sum(vals) / len(vals):>10.1f}{max(vals):>10.1f}{min(vals):>10.1f}")
    sent = samples[-1]["sent_mb"] - samples[0]["sent_mb"]
    print(f"Отправлено по сети за время мониторинга: {sent:.1f} МБ")


def main():
    psutil.cpu_percent(interval=None)   # первый вызов всегда 0, «прогреваем»
    samples = []
    with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["time", "cpu", "ram", "disk", "sent_mb", "alert"])
        writer.writeheader()
        for _ in range(SAMPLES):
            time.sleep(INTERVAL)
            s = take_sample()
            alerts = check_alerts(s)
            s["alert"] = "; ".join(alerts)
            writer.writerow(s)
            samples.append(s)
            mark = " <-- ВНИМАНИЕ: " + s["alert"] if alerts else ""
            print(f"{s['time']} CPU {s['cpu']:5.1f}% RAM {s['ram']:5.1f}% DISK {s['disk']:5.1f}% "
                  f"SENT {s['sent_mb']:8.1f} МБ{mark}")
    print(f"\nЖурнал сохранён в {LOG_FILE}")
    print_stats(samples)


if __name__ == "__main__":
    main()
