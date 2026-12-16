"""Read-only process monitor with search, sorting, and refresh controls."""

import argparse
import math
import sys
import time

import psutil


def snapshot(search, sort_by, limit):
    processes = []
    skipped = 0
    for process in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            info = process.info
            name = info.get("name") or "(unknown)"
            if search and search.casefold() not in name.casefold():
                continue
            memory = info["memory_info"].rss if info.get("memory_info") else 0
            cpu = process.cpu_percent(interval=None)
            processes.append((name, info["pid"], cpu, memory))
        except (psutil.Error, OSError):
            skipped += 1
            continue
    key = {
        "cpu": lambda item: item[2],
        "memory": lambda item: item[3],
        "name": lambda item: item[0].casefold(),
    }[sort_by]
    return sorted(processes, key=key, reverse=sort_by != "name")[:limit], skipped


def human_size(size):
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.1f} {unit}"
        value /= 1024


def show(search, sort_by, limit, interval, refresh):
    if refresh and sys.stdout.isatty():
        print("\033[2J\033[H", end="")
    rows, skipped = snapshot(search, sort_by, limit)
    print("proctop — read-only process monitor")
    print(f"Search: {search or '(all)'}  Sort: {sort_by}  Refresh: {interval:g}s")
    print(f"{'PID':>8}  {'CPU %':>7}  {'MEMORY':>11}  PROCESS")
    print("-" * 66)
    for name, pid, cpu, memory in rows:
        print(f"{pid:>8}  {cpu:>7.1f}  {human_size(memory):>11}  {name[:40]}")
    if not rows:
        print("No matching processes.")
    if skipped:
        print(f"Skipped {skipped} process(es) that disappeared or could not be read.")
    print(f"\nShowing {len(rows)} process(es). Press Ctrl+C to stop.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", "-s", default="", help="filter process names (case-insensitive)")
    parser.add_argument("--sort", choices=("cpu", "memory", "name"), default="cpu")
    parser.add_argument("--interval", "-i", type=float, default=2.0, help="refresh interval in seconds (default: 2)")
    parser.add_argument("--limit", type=int, default=20, help="maximum displayed processes (default: 20)")
    parser.add_argument("--once", action="store_true", help="take one snapshot and exit")
    args = parser.parse_args()
    if not math.isfinite(args.interval) or args.interval < 0.5 or args.interval > 60:
        parser.error("--interval must be between 0.5 and 60 seconds")
    if not 1 <= args.limit <= 500:
        parser.error("--limit must be between 1 and 500")
    watch = not args.once and sys.stdout.isatty()
    try:
        while True:
            show(args.search, args.sort, args.limit, args.interval, watch)
            if not watch:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped.")
    except psutil.Error as error:
        print(f"proctop: unable to read process information: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
