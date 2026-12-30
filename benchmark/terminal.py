#!/usr/bin/env python3
"""PTY latency to complete synchronized frames (POSIX, Python 3.11+).

mach build . -p release
python3 benchmark/terminal.py out/linux-x86_64/release/bin/zunk --runs 3

Fresh temp home and workspace per process. No credentials or external model.
The loopback model sends one piece at a time, waiting for each visible update.
Compare the same build profile and arguments. Wall times aren't CI thresholds.
"""

import argparse
from collections import defaultdict
from contextlib import contextmanager
import errno
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import pty
import queue
import re
import select
import statistics
import subprocess
import tempfile
import termios
import threading
from time import perf_counter

FRAME_START = b'\x1b[?2026h'
FRAME_END = b'\x1b[?2026l'
CSI_RE = re.compile(rb'\x1b\[[0-9;?]*[ -/]*[@-~]')
CURSOR_POS_RE = re.compile(rb'\x1b\[(\d+);(\d+)H')
CONV_ROW_RE = re.compile(rb'\x1b\[(?:[1-9]|[12]\d|3[0-3]);\d+H')


class BenchmarkHTTPServer(ThreadingHTTPServer):
    """Loopback HTTP server with daemon request threads."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, server_address, RequestHandlerClass):
        super().__init__(server_address, RequestHandlerClass)
        self.pieces = queue.Queue()


class Model(BaseHTTPRequestHandler):
    """OpenAI-compatible loopback handler streaming queued text deltas."""

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(b'{"data":[{"id":"local"}]}')

    def do_POST(self):
        raw_length = self.headers.get('Content-Length')
        if raw_length is None:
            self.send_error(411, 'Missing Content-Length')
            return
        try:
            content_length = int(raw_length.strip())
        except ValueError:
            self.send_error(400, 'Malformed Content-Length')
            return
        if content_length < 0:
            self.send_error(400, 'Invalid Content-Length')
            return

        remaining = content_length
        while remaining > 0:
            chunk = self.rfile.read(remaining)
            if not chunk:
                self.send_error(400, 'Truncated request body')
                return
            remaining -= len(chunk)

        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.end_headers()
        try:
            while True:
                piece = self.server.pieces.get(timeout=30)
                if piece is None:
                    break
                data = json.dumps({'choices': [{'delta': {'content': piece}}]})
                self.wfile.write(f'data: {data}\n\n'.encode())
                self.wfile.flush()
            self.wfile.write(b'data: {"choices":[{"delta":{},"finish_reason":"stop"}]}\n\n')
            self.wfile.write(b'data: [DONE]\n\n')
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, queue.Empty):
            return


class PtyReader:
    """Buffered reader for complete mode-2026 synchronized PTY frames."""

    def __init__(self, fd: int):
        self.fd = fd
        self.pending = b''

    def _read_chunk(self) -> bytes:
        try:
            return os.read(self.fd, 65536)
        except OSError as exc:
            if exc.errno == errno.EIO:
                return b''
            raise

    def drain(self) -> None:
        """Discard stale bytes and completed frames already waiting on the PTY."""
        while select.select([self.fd], [], [], 0)[0]:
            chunk = self._read_chunk()
            if not chunk:
                break
            self.pending += chunk

        if FRAME_END in self.pending:
            _, _, tail = self.pending.rpartition(FRAME_END)
            self.pending = tail

    def read_until(self, predicate, timeout: float = 12.0) -> bytes:
        """Read complete synchronized frames until predicate(frame_bytes) holds."""
        collected = b''
        deadline = perf_counter() + timeout

        while True:
            while FRAME_END in self.pending:
                frame, _, rest = self.pending.partition(FRAME_END)
                complete = frame + FRAME_END
                self.pending = rest
                collected += complete
                if predicate(complete):
                    return collected

            remaining = deadline - perf_counter()
            if remaining <= 0:
                raise TimeoutError(f'timed out waiting for frame: {collected[-500:]!r}')

            ready, _, _ = select.select([self.fd], [], [], remaining)
            if not ready:
                raise TimeoutError(f'timed out waiting for frame: {collected[-500:]!r}')

            chunk = self._read_chunk()
            if not chunk:
                raise EOFError(f'PTY closed before matching frame: {(collected + self.pending)[-500:]!r}')
            self.pending += chunk


def seed(folder: Path, turns: int, lines: int) -> None:
    """Seed a synthetic session with wrapping prose, tool calls, and a large diff."""
    entries = []

    def message(**data):
        # Resume scans for the compact kind field written by the journal.
        entry = dict(id=len(entries) + 1, at=1, by='loop', kind='message', data=data)
        entries.append(json.dumps(entry, separators=(',', ':')))

    for i in range(turns):
        message(
            role='assistant',
            text=f'Item{i}: a **formatted** paragraph with `inline` code, enough words to wrap at a narrower width.',
            calls=[dict(id=str(i), name='read', input=dict(path=f'src/file{i}.txt'))],
        )
        message(role='tool', call=str(i), ok=True, text='a\nb\nc')

    edit = dict(path='large.diff', old='old value\n' * lines, new='new value\n' * lines)
    message(role='assistant', text='', calls=[dict(id='big', name='edit', input=edit)])
    diff = dict(added=lines, removed=lines, text='@@ line 1 @@\n' + '-old value\n' * lines + '+new value\n' * lines)
    message(role='tool', call='big', ok=True, text='edited', diff=diff)

    sessions = folder / '.zunk/session'
    sessions.mkdir(parents=True)
    (sessions / '20260101-000000.jsonl').write_text('\n'.join(entries) + '\n')


def locate_marker(frame_bytes: bytes, marker: bytes) -> tuple[int, int]:
    """Return 1-based (col, row) where marker starts inside a rendered frame."""
    prefix = frame_bytes.split(marker, 1)[0]
    matches = list(CURSOR_POS_RE.finditer(prefix))
    if not matches:
        raise ValueError(f'could not locate cursor position before {marker!r}')
    last = matches[-1]
    row = int(last.group(1))
    start_col = int(last.group(2))
    visible_tail = CSI_RE.sub(b'', prefix[last.end():])
    return start_col + len(visible_tail), row


def sgr_click(col: int, row: int) -> bytes:
    """Encode a left mouse press and release in SGR 1006 format."""
    return f'\x1b[<0;{col};{row}M\x1b[<0;{col};{row}m'.encode()


def stream_marker(step: int) -> str:
    """Build a fixed-width token guaranteed to differ in every column from step - 1."""
    base = ord('A') if step % 2 == 0 else ord('a')
    return ''.join(chr(base + ((step * 3 + offset) % 26)) for offset in range(10))


def is_scroll_frame(frame_bytes: bytes) -> bool:
    """Return whether a synchronized frame updated the conversation viewport."""
    if any(token in frame_bytes for token in (b'Item', b'read', b'src/file', b'large.diff', b'Scrolled up')):
        return True
    return CONV_ROW_RE.search(frame_bytes) is not None


@contextmanager
def session(args, model, samples, resume: bool):
    """Launch zunk inside an isolated workspace and PTY, yielding (reader, first_frame)."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        config_dir = folder / '.zunk'
        config_dir.mkdir(parents=True)
        (config_dir / 'zunk.toml').write_text(
            f'[setting.terminal]\n'
            f'sidebar = false\n'
            f'[setting.models]\n'
            f'model = "bench/local"\n'
            f'[setting.openai.providers.bench]\n'
            f'url = "http://127.0.0.1:{model.server_port}/v1"\n'
        )

        cmd = [str(args.binary)]
        if resume:
            seed(folder, args.turns, args.lines)
            cmd.append('-c')

        master, slave = pty.openpty()
        proc = None
        try:
            try:
                termios.tcsetwinsize(slave, (38, 112))
                env = dict(
                    HOME=tmp,
                    PATH=os.environ['PATH'],
                    TERM='xterm-256color',
                    LANG='C.UTF-8',
                )
                start = perf_counter()
                proc = subprocess.Popen(
                    cmd,
                    cwd=tmp,
                    env=env,
                    stdin=slave,
                    stdout=slave,
                    stderr=slave,
                )
            finally:
                os.close(slave)

            reader = PtyReader(master)
            expected = b'large.diff' if resume else b'Chat'
            first = reader.read_until(lambda frame: expected in frame)
            samples['resume' if resume else 'startup'].append(perf_counter() - start)
            yield reader, first
        finally:
            if proc is not None:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            os.close(master)


def run(args, model, samples) -> None:
    """Execute one full benchmark pass of startup, resume, interaction, resize, and streaming."""
    with session(args, model, samples, False):
        pass

    with session(args, model, samples, True) as (reader, first):
        def measure(name: str, send, predicate) -> None:
            reader.drain()
            start = perf_counter()
            send()
            reader.read_until(predicate)
            samples[name].append(perf_counter() - start)

        diff_col, diff_row = locate_marker(first, b'large.diff')
        measure('expand diff', lambda: os.write(reader.fd, sgr_click(diff_col, diff_row)), lambda frame: b'new value' in frame)
        measure('collapse diff', lambda: os.write(reader.fd, sgr_click(diff_col + 1, diff_row)), lambda frame: b'large.diff' in frame)

        wheel_y = max(2, diff_row // 2)
        wheel_up = f'\x1b[<64;{diff_col};{wheel_y}M'.encode()
        wheel_down = f'\x1b[<65;{diff_col};{wheel_y}M'.encode()
        for _ in range(args.steps):
            measure('wheel up', lambda: os.write(reader.fd, wheel_up), is_scroll_frame)
        for _ in range(args.steps):
            measure('wheel down', lambda: os.write(reader.fd, wheel_down), is_scroll_frame)

        for width in (72, 96, 80, 112):
            measure(
                'resize',
                lambda w=width: termios.tcsetwinsize(reader.fd, (38, w)),
                lambda frame: b'large.diff' in frame,
            )

        reader.drain()
        os.write(reader.fd, b'bench\r')
        model.pieces.put('```python\n' + 'print(123)\n' * args.lines + 'startstream')
        reader.read_until(lambda frame: b'startstream' in frame)
        for i in range(args.steps):
            token = stream_marker(i)
            measure('stream code', lambda tok=token: model.pieces.put('\n' + tok), lambda frame, tok=token.encode(): tok in frame)
        model.pieces.put('\n```\nendstream')
        reader.read_until(lambda frame: b'endstream' in frame)
        model.pieces.put(None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=lambda s: Path(s).resolve(strict=True))
    parser.add_argument('--runs', type=int, default=3)
    parser.add_argument('--turns', type=int, default=500)
    parser.add_argument('--lines', type=int, default=1000)
    parser.add_argument('--steps', type=int, default=10)
    args = parser.parse_args()

    samples = defaultdict(list)
    print(args, flush=True)
    with BenchmarkHTTPServer(('127.0.0.1', 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        for _ in range(args.runs):
            model.pieces = queue.Queue()
            run(args, model, samples)
        model.shutdown()

    for name, times in samples.items():
        p95 = sorted(times)[math.ceil(0.95 * len(times)) - 1]
        print(f'{name:16} n={len(times):3} median={1000 * statistics.median(times):8.2f} ms  p95={1000 * p95:8.2f} ms')


if __name__ == '__main__':
    main()
