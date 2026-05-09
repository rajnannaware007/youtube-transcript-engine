import time
from pathlib import Path
from rich.live import Live
from rich.table import Table
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn, FileSizeColumn, TransferSpeedColumn
from rich.console import Console
from rich.panel import Panel
from rich.columns import Columns
from rich import box
from datetime import datetime

AUDIO_DIR = Path(r"C:\Projects\transcripts\audio")
TOTAL = 1847
REFRESH = 3  # seconds

console = Console()

def get_stats():
    files = list(AUDIO_DIR.glob("*"))
    m4a = [f for f in files if f.suffix == ".m4a"]
    webm = [f for f in files if f.suffix == ".webm"]
    total_bytes = sum(f.stat().st_size for f in files if f.is_file())
    return len(m4a), len(webm), total_bytes

def make_table(m4a, webm, total_bytes, speed, eta_str):
    done = m4a + webm
    pct = done / TOTAL * 100
    bar_filled = int(pct / 2)
    bar = f"[green]{'█' * bar_filled}[/green][dim]{'░' * (50 - bar_filled)}[/dim]"

    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 1))
    table.add_column(style="bold cyan", width=20)
    table.add_column(width=60)

    table.add_row("Progress", f"{bar} {pct:.1f}%")
    table.add_row("Files", f"[green]{done}[/green] / {TOTAL}  ([green]m4a: {m4a}[/green]  [yellow]webm: {webm}[/yellow])")
    table.add_row("Downloaded", f"{total_bytes / 1024**3:.2f} GB  (~{TOTAL * total_bytes / max(done,1) / 1024**3:.1f} GB est. total)")
    table.add_row("Speed", speed)
    table.add_row("ETA", eta_str)
    table.add_row("Updated", datetime.now().strftime("%H:%M:%S"))
    return table

prev_count = 0
prev_time = time.time()
prev_bytes = 0

with Live(console=console, refresh_per_second=1, screen=False) as live:
    while True:
        m4a, webm, total_bytes = get_stats()
        done = m4a + webm
        now = time.time()

        elapsed = now - prev_time
        count_delta = done - prev_count
        bytes_delta = total_bytes - prev_bytes

        if elapsed > 0 and count_delta > 0:
            files_per_hr = count_delta / elapsed * 3600
            remaining = TOTAL - done
            eta_secs = remaining / (count_delta / elapsed) if count_delta > 0 else 0
            eta_hrs = int(eta_secs // 3600)
            eta_mins = int((eta_secs % 3600) // 60)
            eta_str = f"{eta_hrs}h {eta_mins}m"
            speed = f"{files_per_hr:.0f} files/hr  ({bytes_delta/elapsed/1024**2:.1f} MB/s)"
        else:
            eta_str = "calculating..."
            speed = "calculating..."

        prev_count = done
        prev_bytes = total_bytes
        prev_time = now

        live.update(Panel(make_table(m4a, webm, total_bytes, speed, eta_str),
                          title="[bold]Audio Download Monitor[/bold]",
                          subtitle="Ctrl+C to stop monitoring (download continues)"))

        time.sleep(REFRESH)
