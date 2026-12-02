"""ЛР1. Автоматическая инвентаризация компьютера."""
import json
import platform
import socket
from datetime import datetime

import psutil


def get_system_info():
    return {
        "hostname": socket.gethostname(),
        "os": platform.system(),
        "os_version": platform.version(),
        "architecture": platform.machine(),
        "boot_time": datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M"),
    }


def get_cpu_info():
    freq = psutil.cpu_freq()
    return {
        "model": platform.processor(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "max_freq_mhz": round(freq.max) if freq else None,
        "load_percent": psutil.cpu_percent(interval=1),
    }


def get_memory_info():
    mem = psutil.virtual_memory()
    return {
        "total_gb": round(mem.total / 1024**3, 1),
        "used_percent": mem.percent,
        "available_gb": round(mem.available / 1024**3, 1),
    }


def get_disk_info():
    disks = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except PermissionError:
            continue
        disks.append({
            "device": part.device,
            "mountpoint": part.mountpoint,
            "fs": part.fstype,
            "total_gb": round(usage.total / 1024**3, 1),
            "used_percent": usage.percent,
        })
    return disks


# Задание 2
def get_network_info():
    """Список сетевых интерфейсов: имя, IPv4, маска, MAC.
    Интерфейсы без IPv4-адреса пропускаются."""
    interfaces = []
    for name, addrs in psutil.net_if_addrs().items():
        ipv4 = netmask = mac = None
        for a in addrs:
            if a.family == socket.AF_INET:          # IPv4
                ipv4, netmask = a.address, a.netmask
            elif a.family == psutil.AF_LINK:        # MAC-адрес
                mac = a.address.replace("-", ":").upper()
        if ipv4 is None:
            continue
        interfaces.append({"name": name, "ipv4": ipv4, "netmask": netmask, "mac": mac})
    return interfaces


# Задание 3
def analyze(passport):
    """Правила анализа паспорта, возвращает список рекомендаций."""
    rec = []
    ram = passport["memory"]["total_gb"]
    cores = passport["cpu"]["physical_cores"] or 0
    if ram < 8:
        rec.append("Недостаточно памяти для виртуальных машин и Docker")
    if ram >= 16 and cores >= 6:
        rec.append("Подходит для одновременной работы нескольких VM")
    for d in passport["disks"]:
        if d["used_percent"] > 85:
            rec.append(f"Освободить место на диске {d['device']} (занято {d['used_percent']}%)")
    if cores < 4:
        rec.append("Процессор может стать узким местом (bottleneck)")
    # Собственное правило: адрес APIPA 169.254.x.x означает, что интерфейс
    # не получил адрес от DHCP-сервера (кабель не подключен или DHCP недоступен)
    for n in passport.get("network", []):
        if n["ipv4"].startswith("169.254."):
            rec.append(f"Интерфейс «{n['name']}» имеет адрес APIPA {n['ipv4']}: "
                       f"нет связи с DHCP, проверить подключение или отключить неиспользуемый адаптер")
    if not rec:
        rec.append("Замечаний нет: ресурсы в пределах нормы")
    return rec


def main():
    passport = {
        "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "system": get_system_info(),
        "cpu": get_cpu_info(),
        "memory": get_memory_info(),
        "disks": get_disk_info(),
        "network": get_network_info(),
    }
    passport["recommendations"] = analyze(passport)
    filename = f"passport_{passport['system']['hostname']}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(passport, f, indent=2, ensure_ascii=False)
    print(json.dumps(passport, indent=2, ensure_ascii=False))
    print(f"\nПаспорт сохранён в файл {filename}")


if __name__ == "__main__":
    main()
