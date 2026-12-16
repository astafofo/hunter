# proctop

A read-only terminal process monitor that displays process names, PIDs, CPU use, and resident memory.

## Features

- Case-insensitive name search
- Sort by CPU, memory, or process name
- Adjustable refresh interval and row limit
- One-shot mode for scripts and non-interactive terminals
- Does not signal, stop, or modify processes

## Requirements

Python 3.9 or newer and `psutil`.

## Installation

```bash
python -m pip install -r requirements.txt
```

## Usage

```bash
python main.py --help
python main.py --once
python main.py --search python --sort memory --interval 1
python main.py --sort name --limit 40
```

In an interactive terminal, it refreshes continuously until Ctrl+C. Redirected output defaults to one snapshot; use `--once` explicitly for scripts.

## Migration note

This replaces the previous `hunter` project with a read-only process monitor. Existing commits remain in history; previous releases, if any, are unchanged.

## Author

Astafofo — [GitHub](https://github.com/astafofo) · [Website](https://astafofo-site.vercel.app)
