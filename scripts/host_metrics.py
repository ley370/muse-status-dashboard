#!/usr/bin/env python3
"""运行主机指标采集 (零模型, 只读): 负载/内存/磁盘/已运行时间, 输出单行 JSON。

用法: python3 host_metrics.py [--disk-path <路径>]
口径与状态面板统一: 当前值/总量 (百分比)。仅读 /proc 与 statvfs, 不联网不写文件。
磁盘默认测家目录所在文件系统 (容器里 / 往往是 overlay 小盘, 不是数据盘)。
"""
import json
import os
import sys
import time


def meminfo() -> dict:
    info = {}
    with open("/proc/meminfo", encoding="utf-8") as fh:
        for line in fh:
            key, _, rest = line.partition(":")
            info[key] = int(rest.split()[0]) * 1024  # kB -> bytes
    return info


def main() -> int:
    disk_path = os.path.expanduser("~")
    if "--disk-path" in sys.argv:
        disk_path = sys.argv[sys.argv.index("--disk-path") + 1]
    load1, load5, load15 = os.getloadavg()
    cpu = os.cpu_count() or 1
    mem = meminfo()
    total, avail = mem["MemTotal"], mem["MemAvailable"]
    st = os.statvfs(disk_path)
    disk_total = st.f_blocks * st.f_frsize
    disk_free = st.f_bavail * st.f_frsize
    with open("/proc/uptime", encoding="utf-8") as fh:
        uptime_s = float(fh.read().split()[0])
    print(json.dumps({
        "ts": int(time.time()),
        "cpu_count": cpu,
        "load": [round(load1, 2), round(load5, 2), round(load15, 2)],
        "load_per_cpu": round(load1 / cpu, 2),
        "mem_total_bytes": total,
        "mem_available_bytes": avail,
        "mem_available_pct": round(avail / total * 100, 1),
        "disk_total_bytes": disk_total,
        "disk_free_bytes": disk_free,
        "disk_free_pct": round(disk_free / disk_total * 100, 1),
        "uptime_seconds": int(uptime_s),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
