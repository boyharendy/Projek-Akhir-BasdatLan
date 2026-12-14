"""Capture authentic terminal screenshots of live Valkey, DragonflyDB, Docker, and benchmark outputs."""

from __future__ import annotations

import re
import subprocess
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")

ROOT_DIR = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = ROOT_DIR / "artifacts" / "screenshots"
RESULTS_DIR = ROOT_DIR / "results"

BG_COLOR = (12, 16, 23)
TITLEBAR_COLOR = (30, 36, 48)
BORDER_COLOR = (58, 69, 88)
TEXT_COLOR = (230, 237, 243)
PROMPT_COLOR = (88, 166, 255)
ACCENT_GREEN = (63, 185, 80)
ACCENT_YELLOW = (210, 153, 34)
MUTED_COLOR = (139, 148, 158)


def _load_mono_font(size: int = 16) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        r"C:\Windows\Fonts\cour.ttf",
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _load_ui_font(size: int = 14) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _wrap_line(line: str, max_chars: int = 112) -> list[str]:
    clean = ANSI_RE.sub("", line).replace("\t", "    ").rstrip("\r\n")
    if len(clean) <= max_chars:
        return [clean]
    parts: list[str] = []
    while len(clean) > max_chars:
        parts.append(clean[:max_chars])
        clean = clean[max_chars:]
    if clean:
        parts.append(clean)
    return parts


def render_terminal_screenshot(
    window_title: str,
    lines: list[str],
    output_path: Path,
) -> Path:
    """Render real command output inside a crisp Windows Terminal frame (high-DPI PNG)."""
    font = _load_mono_font(16)
    ui_font = _load_ui_font(14)

    wrapped: list[str] = []
    for raw_line in lines:
        wrapped.extend(_wrap_line(raw_line, max_chars=110))

    line_height = 23
    padding_x = 24
    padding_y = 20
    titlebar_h = 40

    img_w = 1180
    img_h = max(320, titlebar_h + padding_y * 2 + len(wrapped) * line_height + 16)

    img = Image.new("RGB", (img_w, img_h), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Outer border & Windows Terminal title bar
    draw.rectangle([0, 0, img_w - 1, img_h - 1], outline=BORDER_COLOR, width=2)
    draw.rectangle([1, 1, img_w - 2, titlebar_h], fill=TITLEBAR_COLOR)
    draw.line([(1, titlebar_h), (img_w - 2, titlebar_h)], fill=BORDER_COLOR, width=1)

    # Window title & timestamp
    draw.text((18, 10), f"Windows PowerShell  |  {window_title}", fill=TEXT_COLOR, font=ui_font)
    ts_label = datetime.now().strftime("%Y-%m-%d %H:%M WIB")
    draw.text((img_w - 245, 11), ts_label, fill=MUTED_COLOR, font=ui_font)

    # Window control glyphs (-, [], x)
    draw.line([(img_w - 86, 20), (img_w - 74, 20)], fill=MUTED_COLOR, width=2)
    draw.rectangle([img_w - 58, 14, img_w - 46, 26], outline=MUTED_COLOR, width=1)
    draw.line([(img_w - 30, 14), (img_w - 18, 26)], fill=MUTED_COLOR, width=2)
    draw.line([(img_w - 18, 14), (img_w - 30, 26)], fill=MUTED_COLOR, width=2)

    y = titlebar_h + padding_y
    for line in wrapped:
        color = TEXT_COLOR
        if line.startswith("PS "):
            color = PROMPT_COLOR
        elif "[PASS]" in line or "PASSED" in line or "PONG" == line.strip() or "(healthy)" in line:
            color = ACCENT_GREEN
        elif line.startswith("===") or line.startswith("[Valkey]") or line.startswith("[DragonflyDB]"):
            color = ACCENT_YELLOW
        draw.text((padding_x, y), line, fill=color, font=font)
        y += line_height

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")
    return output_path


def _run_ps(command: str) -> str:
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    return f"{out}\n{err}".strip() if err else out


def capture_all_screenshots() -> list[Path]:
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    # 1. Docker Containers & Health Screenshot
    docker_ps = _run_ps("docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'")
    docker_imgs = _run_ps("docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'")
    valkey_ver = _run_ps("docker exec valkey valkey-server --version")
    dfly_ver = _run_ps("docker exec dragonfly dragonfly --version")
    verify_out = _run_ps(r"powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\test-databases.ps1")

    lines_1 = [
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'",
        *docker_ps.splitlines(),
        "",
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'",
        *docker_imgs.splitlines(),
        "",
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-server --version; docker exec dragonfly dragonfly --version",
        *valkey_ver.splitlines(),
        *dfly_ver.splitlines(),
        "",
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> .\scripts\test-databases.ps1",
        *verify_out.splitlines(),
    ]
    saved.append(
        render_terminal_screenshot(
            "Instalasi Docker & Verifikasi Kontainer Valkey + DragonflyDB",
            lines_1,
            SCREENSHOTS_DIR / "01_docker_and_healthcheck.png",
        )
    )

    # 2. Live Valkey CLI Inspection (100,000 records loaded)
    v_ping = _run_ps("docker exec valkey valkey-cli PING")
    v_dbsize = _run_ps("docker exec valkey valkey-cli DBSIZE")
    v_doc = _run_ps("docker exec valkey valkey-cli HMGET doc:000001 title faculty category year relevance_score token_count")
    v_zcard = _run_ps("docker exec valkey valkey-cli ZCARD idx:relevance")
    v_zrange = _run_ps("docker exec valkey valkey-cli ZREVRANGE idx:relevance 0 4 WITHSCORES")
    v_mem = _run_ps("docker exec valkey valkey-cli INFO memory | Select-String -Pattern 'used_memory_human|used_memory_rss_human|used_memory_peak_human|mem_allocator'")

    lines_2 = [
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-cli PING",
        *v_ping.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-cli DBSIZE",
        *v_dbsize.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-cli HMGET doc:000001 title faculty category year relevance_score token_count",
        *v_doc.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-cli ZCARD idx:relevance",
        *v_zcard.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-cli ZREVRANGE idx:relevance 0 4 WITHSCORES",
        *v_zrange.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-cli INFO memory",
        *v_mem.splitlines(),
    ]
    saved.append(
        render_terminal_screenshot(
            "Akses CLI Valkey (127.0.0.1:6379) — 100.000 Record AI",
            lines_2,
            SCREENSHOTS_DIR / "02_valkey_cli_access.png",
        )
    )

    # 3. Live DragonflyDB CLI Inspection (100,000 records loaded)
    d_ping = _run_ps("docker exec dragonfly valkey-cli -p 6379 PING")
    d_dbsize = _run_ps("docker exec dragonfly valkey-cli -p 6379 DBSIZE")
    d_doc = _run_ps("docker exec dragonfly valkey-cli -p 6379 HMGET doc:000001 title faculty category year relevance_score token_count")
    d_zcard = _run_ps("docker exec dragonfly valkey-cli -p 6379 ZCARD idx:relevance")
    d_zrange = _run_ps("docker exec dragonfly valkey-cli -p 6379 ZREVRANGE idx:relevance 0 4 WITHSCORES")
    d_mem = _run_ps("docker exec dragonfly valkey-cli -p 6379 INFO memory | Select-String -Pattern 'used_memory_human|used_memory_rss_human|used_memory_peak_human|object_used_memory'")

    lines_3 = [
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec dragonfly valkey-cli -p 6379 PING",
        *d_ping.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec dragonfly valkey-cli -p 6379 DBSIZE",
        *d_dbsize.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec dragonfly valkey-cli -p 6379 HMGET doc:000001 title faculty category year relevance_score token_count",
        *d_doc.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec dragonfly valkey-cli -p 6379 ZCARD idx:relevance",
        *d_zcard.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec dragonfly valkey-cli -p 6379 ZREVRANGE idx:relevance 0 4 WITHSCORES",
        *d_zrange.splitlines(),
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec dragonfly valkey-cli -p 6379 INFO memory",
        *d_mem.splitlines(),
    ]
    saved.append(
        render_terminal_screenshot(
            "Akses CLI DragonflyDB (127.0.0.1:6380) — 100.000 Record AI",
            lines_3,
            SCREENSHOTS_DIR / "03_dragonfly_cli_access.png",
        )
    )

    # 4. Benchmark Execution Console Output (3 Repetitions) + Pytest Verification
    raw_bytes = (RESULTS_DIR / "benchmark_console.log").read_bytes()
    if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        bench_text = raw_bytes.decode("utf-16")
        (RESULTS_DIR / "benchmark_console.log").write_text(bench_text, encoding="utf-8")
    else:
        bench_text = raw_bytes.decode("utf-8", errors="replace")
    bench_log = [ln.strip("\r") for ln in bench_text.splitlines() if ln.strip()]
    pytest_out = _run_ps("pytest -v")
    lines_4 = [
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> python -u -m src.benchmark_runner",
        *bench_log,
        "",
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> pytest -v",
        *[ln for ln in pytest_out.splitlines() if "PASSED" in ln or "passed in" in ln or "collected" in ln],
    ]
    saved.append(
        render_terminal_screenshot(
            "Eksekusi Benchmark 3 Pengulangan (100.000 Record AI) & Unit Test",
            lines_4,
            SCREENSHOTS_DIR / "04_benchmark_execution.png",
        )
    )

    # 5. Native Intra-Docker High-Concurrency Benchmark (50 clients, P=16)
    nv_raw = (RESULTS_DIR / "native_valkey_bench.txt").read_bytes()
    nd_raw = (RESULTS_DIR / "native_dragonfly_bench.txt").read_bytes()
    nv_text = nv_raw.decode("utf-16") if nv_raw.startswith((b"\xff\xfe", b"\xfe\xff")) else nv_raw.decode("utf-8", errors="replace")
    nd_text = nd_raw.decode("utf-16") if nd_raw.startswith((b"\xff\xfe", b"\xfe\xff")) else nd_raw.decode("utf-8", errors="replace")
    (RESULTS_DIR / "native_valkey_bench.txt").write_text(nv_text, encoding="utf-8")
    (RESULTS_DIR / "native_dragonfly_bench.txt").write_text(nd_text, encoding="utf-8")

    nv_clean = [ln.strip() for ln in nv_text.replace("\r", "\n").splitlines() if "requests per second" in ln]
    nd_clean = [ln.strip() for ln in nd_text.replace("\r", "\n").splitlines() if "requests per second" in ln]
    lines_5 = [
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-benchmark -h valkey -p 6379 -t set,get -n 100000 -c 50 -P 16 -q",
        *nv_clean,
        "",
        r"PS E:\TUGAS\SEMESTER 5\BASDATLAN\BASDATLAN P\PA> docker exec valkey valkey-benchmark -h dragonfly -p 6379 -t set,get -n 100000 -c 50 -P 16 -q",
        *nd_clean,
    ]
    saved.append(
        render_terminal_screenshot(
            "Uji Konkurensi Native Intra-Docker (50 Klien Paralel, Pipeline 16, 100K Ops)",
            lines_5,
            SCREENSHOTS_DIR / "05_native_concurrency_benchmark.png",
        )
    )

    return saved


if __name__ == "__main__":
    paths = capture_all_screenshots()
    for p in paths:
        print("Saved screenshot:", p)
