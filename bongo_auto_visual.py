"""Click the calibrated free chest button in a visible Windows Bongo Cat window."""
import argparse
import ctypes as C
from ctypes import wintypes as W
from pathlib import Path
import json
import os
import time

EXE = "bongocat.exe"
OFFSETS = [(x, y) for y in range(-15, 16, 5) for x in range(-15, 16, 5)]
FORMAT = 1

def matches(reference, current):
    if current is None or len(reference) != len(OFFSETS) or len(current) != len(reference):
        return False
    diffs = [max(abs(a - b) for a, b in zip(left, right))
             for left, right in zip(reference, current)]
    return max(diffs) <= 35 and sum(diffs) <= 5 * len(diffs) and sum(d <= 12 for d in diffs) >= 46

class ReadyGate:
    def __init__(self):
        self.streak = 0
        self.absent = 0
        self.armed = True
        self.last = float("-inf")

    def observe(self, visible_match, now, idle):
        if visible_match is None:
            self.streak = self.absent = 0
            return False
        if not visible_match:
            self.streak = 0
            self.absent += 1
            if self.absent >= 5 and now - self.last >= 20:
                self.armed = True
            return False
        self.absent = 0
        self.streak = min(self.streak + 1, 2)
        return self.armed and self.streak >= 2 and idle

    def clicked(self, now):
        self.armed = False
        self.streak = self.absent = 0
        self.last = now

def self_test():
    import unittest

    class Test(unittest.TestCase):
        def test_similarity(self):
            ref = [(225, 175, 37)] * 49
            self.assertTrue(matches(ref, [(222, 171, 37)] * 49))
            self.assertFalse(matches(ref, [(225, 125, 37)] * 49))
            self.assertFalse(matches(ref, ref[:-1] + [(0, 0, 0)]))
            self.assertFalse(matches(ref, None))

        def test_idle_validation_and_no_repeat(self):
            g = ReadyGate()
            self.assertFalse(g.observe(True, 1, True))
            self.assertFalse(g.observe(True, 2, False))
            self.assertTrue(g.observe(True, 3, True))
            g.clicked(3)
            for now in range(4, 30):
                self.assertFalse(g.observe(True, now, True))
            for now in range(30, 35):
                self.assertFalse(g.observe(None, now, True))
            self.assertFalse(g.observe(True, 35, True))
            self.assertFalse(g.observe(True, 36, True))

        def test_rearm_after_button_disappears(self):
            g = ReadyGate()
            g.clicked(1)
            for now in range(2, 10):
                self.assertFalse(g.observe(False, now, True))
            self.assertFalse(g.observe(True, 11, True))
            for now in range(21, 26):
                self.assertFalse(g.observe(False, now, True))
            self.assertFalse(g.observe(True, 26, True))
            self.assertTrue(g.observe(True, 27, True))

        def test_offscreen_interrupts_positive_streak(self):
            g = ReadyGate()
            self.assertFalse(g.observe(True, 1, True))
            self.assertFalse(g.observe(None, 2, True))
            self.assertFalse(g.observe(True, 3, True))
            self.assertTrue(g.observe(True, 4, True))

    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Test))
    return 0 if result.wasSuccessful() else 1

def bind(lib, name, result, *args):
    f = getattr(lib, name)
    f.restype, f.argtypes = result, args
    return f

class LastInput(C.Structure):
    _fields_ = [("cbSize", W.UINT), ("dwTime", W.DWORD)]

class MouseInput(C.Structure):
    _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("mouseData", W.DWORD),
                ("dwFlags", W.DWORD), ("time", W.DWORD), ("extra", C.c_size_t)]

class InputData(C.Union):
    _fields_ = [("mouse", MouseInput)]

class Input(C.Structure):
    _fields_ = [("type", W.DWORD), ("data", InputData)]

class Windows:
    def __init__(self):
        u, k, g = (C.WinDLL(n, use_last_error=True)
                   for n in ("user32", "kernel32", "gdi32"))
        H, B, D = W.HWND, W.BOOL, W.DWORD
        dpi = bind(u, "SetProcessDpiAwarenessContext", B, C.c_void_p)
        if not dpi(C.c_void_p(-4)):
            bind(u, "SetProcessDPIAware", B)()
        self.key = bind(u, "GetAsyncKeyState", C.c_short, C.c_int)
        self.cursor = bind(u, "GetCursorPos", B, C.POINTER(W.POINT))
        self.at = bind(u, "WindowFromPoint", H, W.POINT)
        self.root = bind(u, "GetAncestor", H, H, W.UINT)
        self.visible = bind(u, "IsWindowVisible", B, H)
        self.minimized = bind(u, "IsIconic", B, H)
        self.client = bind(u, "GetClientRect", B, H, C.POINTER(W.RECT))
        self.to_screen = bind(u, "ClientToScreen", B, H, C.POINTER(W.POINT))
        self.owner = bind(u, "GetWindowThreadProcessId", D, H, C.POINTER(D))
        self.open_process = bind(k, "OpenProcess", W.HANDLE, D, B, D)
        self.image = bind(k, "QueryFullProcessImageNameW", B, W.HANDLE, D,
                          W.LPWSTR, C.POINTER(D))
        self.close = bind(k, "CloseHandle", B, W.HANDLE)
        self.callback = C.WINFUNCTYPE(B, H, W.LPARAM)
        self.enum = bind(u, "EnumWindows", B, self.callback, W.LPARAM)
        self.dc = bind(u, "GetDC", W.HDC, H)
        self.release = bind(u, "ReleaseDC", C.c_int, H, W.HDC)
        self.pixel = bind(g, "GetPixel", D, W.HDC, C.c_int, C.c_int)
        self.last_input = bind(u, "GetLastInputInfo", B, C.POINTER(LastInput))
        self.ticks = bind(k, "GetTickCount", D)
        self.metrics = bind(u, "GetSystemMetrics", C.c_int, C.c_int)
        self.send = bind(u, "SendInput", W.UINT, W.UINT, C.POINTER(Input), C.c_int)
        self.create_mutex = bind(k, "CreateMutexW", W.HANDLE, C.c_void_p, B, W.LPCWSTR)
        self._processes = {}

    def reset_process_cache(self):
        self._processes.clear()

    def game(self, h):
        if not h:
            return False
        if h in self._processes:
            return self._processes[h]
        self._processes[h] = False
        if not self.visible(h) or self.minimized(h):
            return False
        pid = W.DWORD()
        self.owner(h, C.byref(pid))
        handle = self.open_process(0x1000, False, pid.value)
        if not handle:
            return False
        try:
            path = C.create_unicode_buffer(32768)
            size = W.DWORD(len(path))
            if self.image(handle, 0, path, C.byref(size)):
                self._processes[h] = Path(path.value).name.lower() == EXE
            return self._processes[h]
        finally:
            self.close(handle)

    def geometry(self, h):
        p, r = W.POINT(), W.RECT()
        if self.client(h, C.byref(r)) and self.to_screen(h, C.byref(p)):
            return p.x, p.y, r.right - r.left, r.bottom - r.top
        return None

    def windows(self):
        result = []

        @self.callback
        def visit(h, _):
            if self.game(h):
                rect = self.geometry(h)
                if rect and rect[2] >= 31 and rect[3] >= 31:
                    result.append((h, rect))
            return True

        self.enum(visit, 0)
        return result

    def root_at(self, x, y):
        h = self.at(W.POINT(x, y))
        return self.root(h, 2) if h else None

    def cursor_xy(self):
        p = W.POINT()
        return (p.x, p.y) if self.cursor(C.byref(p)) else None

    def hotkey(self, vk):
        return all(self.key(k) & 0x8000 for k in (0x11, 0x12, vk))

    def capture(self, h, x, y):
        # Reject a covered or click-through button, not just an inactive window.
        if any(self.root_at(x + dx, y + dy) != h
               for dx, dy in [(0, 0), (-10, 0), (10, 0), (0, -10), (0, 10)]):
            return None
        screen = self.dc(None)
        if not screen:
            return None
        try:
            pixels = [self.pixel(screen, x + dx, y + dy) for dx, dy in OFFSETS]
            if 0xffffffff in pixels:
                return None
            return [(c & 255, (c >> 8) & 255, (c >> 16) & 255) for c in pixels]
        finally:
            self.release(None, screen)

    def idle(self, ms=3500):
        info = LastInput(C.sizeof(LastInput), 0)
        return (bool(self.last_input(C.byref(info)))
                and ((self.ticks() - info.dwTime) & 0xffffffff) >= ms)

    def click(self, h, x, y):
        prev = self.cursor_xy()
        vx, vy, vw, vh = (self.metrics(i) for i in (76, 77, 78, 79))
        if not prev or min(vw, vh) < 1:
            return False

        def move(px, py):
            # Aim at the middle of the physical pixel on the virtual desktop.
            ax = ((2 * (px - vx) + 1) * 65536) // (2 * vw)
            ay = ((2 * (py - vy) + 1) * 65536) // (2 * vh)
            return Input(0, InputData(MouseInput(ax, ay, 0, 0xC001, 0, 0)))

        if not (vx <= x < vx + vw and vy <= y < vy + vh and
                vx <= prev[0] < vx + vw and vy <= prev[1] < vy + vh):
            return False
        events = (Input * 4)(move(x, y), Input(0, InputData(MouseInput(0, 0, 0, 2, 0, 0))),
                             Input(0, InputData(MouseInput(0, 0, 0, 4, 0, 0))), move(*prev))
        if self.root_at(x, y) != h or self.cursor_xy() != prev or not self.idle():
            return False
        sent = self.send(4, events, C.sizeof(Input))
        if sent == 2:
            # Release the button if only the move and button-down were delivered.
            up = events[2]
            self.send(1, C.byref(up), C.sizeof(Input))
        return sent >= 2

def config_path():
    return Path(os.environ["LOCALAPPDATA"]) / "BongoAutoVisual" / "calibration.json"

def read_profile(path):
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["format"] != FORMAT:
        raise ValueError("Formato de calibracion desconocido")
    w, h = data["size"]
    x, y = data["point"]
    rgb = data["rgb"]
    if not (15 <= x < w - 15 and 15 <= y < h - 15 and len(rgb) == len(OFFSETS)
            and all(len(c) == 3 and all(type(v) is int and 0 <= v <= 255 for v in c)
                    for c in rgb)):
        raise ValueError("Calibracion no valida")
    return data

def calibrate(win):
    cursor = win.cursor_xy()
    if not cursor:
        return None
    x, y = cursor
    h = win.root_at(x, y)
    if not win.game(h):
        print("Pon el puntero sobre el boton de un cofre normal listo.", flush=True)
        return None
    rect = win.geometry(h)
    if not rect:
        return None
    ox, oy, w, height = rect
    dx, dy = x - ox, y - oy
    if not (15 <= dx < w - 15 and 15 <= dy < height - 15):
        print("El punto esta demasiado cerca del borde de la ventana.", flush=True)
        return None
    print("Aparta el puntero del boton durante 3 segundos, sin mover el gato.", flush=True)
    time.sleep(3)
    p = win.cursor_xy()
    if win.geometry(h) != rect or not p or (abs(p[0] - x) <= 18 and abs(p[1] - y) <= 18):
        print("Calibracion cancelada: se movio la ventana o el puntero sigue sobre el boton.", flush=True)
        return None
    rgb = win.capture(h, x, y)
    if rgb is None or len({tuple(channel // 16 for channel in c) for c in rgb}) < 7:
        print("Calibracion cancelada: boton oculto o imagen poco distintiva.", flush=True)
        return None
    return {"format": FORMAT, "size": [w, height], "point": [dx, dy], "rgb": rgb}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--probe", action="store_true", help="find visible game windows without input")
    mode.add_argument("--simulate", action="store_true", help="detect the chest but do not click")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if os.name != "nt":
        parser.error("Se necesita Windows 10/11.")
    win = Windows()
    if args.probe:
        print(f"Ventanas visibles de Bongo Cat detectadas: {len(win.windows())}")
        return 0
    mutex = win.create_mutex(None, False, "Local\\Pilahito.BongoAutoVisual")
    if not mutex:
        print("No se pudo iniciar el programa.")
        return 1
    try:
        if C.get_last_error() == 183:
            print("Bongo Auto Visual ya esta abierto.")
            return 1
        return run(win, args.simulate)
    finally:
        win.close(mutex)

def run(win, simulation):
    path = config_path()
    try:
        profile = read_profile(path)
    except (ValueError, KeyError, TypeError, OSError):
        profile = None
    print("Ctrl+Alt+F8: calibrar sobre un cofre GRATIS y LISTO. Ctrl+Alt+F9: salir.", flush=True)
    print("Simulacion (no pulsa)." if simulation else "Auto-reclamo visual iniciado.", flush=True)
    gate = ReadyGate()
    was_calibrating = False
    next_scan = 0.0
    while not win.hotkey(0x78):  # F9
        now = time.monotonic()
        calibration_key = win.hotkey(0x77)  # F8
        if calibration_key and not was_calibrating:
            win.reset_process_cache()
            new_profile = calibrate(win)
            if new_profile is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                temp_path = path.with_suffix(".tmp")
                temp_path.write_text(json.dumps(new_profile), encoding="utf-8")
                temp_path.replace(path)
                profile = new_profile
                gate = ReadyGate()
                print("Calibracion guardada.", flush=True)
            next_scan = time.monotonic() + 1.0
        was_calibrating = calibration_key
        if now >= next_scan and profile:
            next_scan = now + 0.7
            win.reset_process_cache()
            w, h = profile["size"]
            dx, dy = profile["point"]
            located = []
            for hwnd, (ox, oy, cw, ch) in win.windows():
                if (cw, ch) == (w, h) and win.root_at(ox + dx, oy + dy) == hwnd:
                    located.append((hwnd, ox + dx, oy + dy))
            if len(located) == 1:
                hwnd, x, y = located[0]
                rgb = win.capture(hwnd, x, y)
                seen = None if rgb is None else matches(profile["rgb"], rgb)
                if gate.observe(seen, now, win.idle() or simulation):
                    if simulation:
                        print("Cofre detectado. Simulacion: no se ha pulsado.", flush=True)
                        gate.clicked(now)
                    elif matches(profile["rgb"], win.capture(hwnd, x, y)) and win.click(hwnd, x, y):
                        print("Pulsado el boton calibrado del cofre.", flush=True)
                        gate.clicked(now)
            else:
                gate.observe(None, now, False)
        time.sleep(0.06)
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(0)

