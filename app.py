"""Coverfold - official covers for your anime, series and film folders.

Desktop window: pywebview (Microsoft Edge WebView2, built into Windows 10/11) + an HTML/CSS interface.
Run from source:  python app.py [folder]
"""
import ctypes, json, os, sys, threading, webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import webview  # noqa: E402
import coverfold_core as core  # noqa: E402

APP, VERSION = "Coverfold", "1.0.0"
FROZEN = getattr(sys, "frozen", False)
HERE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


def _settings_file():
    d = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), APP)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "settings.json")


class Api:
    def __init__(self, start_folder=None):
        self._win = None
        self._start = start_folder
        self._sf = _settings_file()
        try:
            with open(self._sf, encoding="utf-8") as f:
                self._s = json.load(f)
        except Exception:
            self._s = {}
        self._results = {}

    # -- settings / start
    def init(self):
        return {"version": VERSION, "settings": self._s,
                "start": self._folder_info(self._start) if self._start and os.path.isdir(self._start) else None}

    def _save(self):
        with open(self._sf, "w", encoding="utf-8") as f:
            json.dump(self._s, f, indent=1)

    def _folder_info(self, path):
        path = os.path.normpath(path)
        name, year = core.clean_name(os.path.basename(path))
        lib, why = core.suggest_library(path)
        has_cover = os.path.exists(os.path.join(path, "folder.ico"))
        return {"path": path, "name": os.path.basename(path), "query": name, "year": year,
                "season": core.detect_season(os.path.basename(path)),
                "suggested": lib, "why": why, "has_cover": has_cover}

    # -- dialogs
    def pick_folder(self):
        r = self._win.create_file_dialog(webview.FOLDER_DIALOG, directory=self._s.get("last_parent", ""))
        if not r:
            return None
        info = self._folder_info(r[0])
        self._s["last_parent"] = os.path.dirname(info["path"])
        self._save()
        return info

    def pick_library(self, start=""):
        r = self._win.create_file_dialog(webview.FOLDER_DIALOG, directory=start or self._s.get("library", ""))
        return os.path.normpath(r[0]) if r else None

    def set_library(self, path):
        self._s["library"] = path or ""
        self._save()
        return True

    # -- search / apply
    def search(self, query, year=None, mode="all", season=None):
        results, errors = core.search(query, year or None, mode, season=season)
        self._results = {f"{r['source']}-{r['id']}": r for r in results}
        return {"results": results, "errors": errors}

    def apply(self, folder, key, library):
        r = self._results.get(key)
        if not r:
            return {"ok": False, "error": "Search again, then choose a cover."}
        try:
            if library:
                os.makedirs(library, exist_ok=True)
            poster = core.fetch_image(r["full"])
            info = core.apply_cover(folder, r, poster, library or None)
            return {"ok": True, "backups": len(info["backups"]), "title": r["title"], "px": f"{poster.width}×{poster.height}"}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def remove(self, folder):
        try:
            core.remove_cover(folder)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # -- misc
    def open_url(self, url):
        if url.startswith(("https://anilist.co/", "https://www.imdb.com/")):
            webbrowser.open(url)

    def reveal(self, path):
        if os.path.isdir(path):
            os.startfile(path)

    def minimize(self):
        self._win.minimize()

    def toggle_max(self):
        self._max = not getattr(self, "_max", False)
        self._win.maximize() if self._max else self._win.restore()

    def close(self):
        self._win.destroy()


def _style_window(win):
    """Windows 11: rounded corners + dark frame for the frameless window."""
    try:
        hwnd = int(win.native.Handle.ToInt64())
        dwm = ctypes.windll.dwmapi
        v = ctypes.c_int(2)   # DWMWCP_ROUND
        dwm.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(v), 4)
        v = ctypes.c_int(1)   # immersive dark mode
        dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(v), 4)
    except Exception:
        pass


def main():
    start = sys.argv[1] if len(sys.argv) > 1 else None
    api = Api(start)
    try:  # the window is sized in physical pixels: scale for 125% / 150% displays
        k = ctypes.windll.user32.GetDpiForSystem() / 96
        sw, sh = ctypes.windll.user32.GetSystemMetrics(0), ctypes.windll.user32.GetSystemMetrics(1)
    except Exception:
        k, sw, sh = 1.0, 1920, 1080
    w, h = min(int(1240 * k), int(sw * 0.92)), min(int(820 * k), int(sh * 0.9))
    win = webview.create_window(APP, os.path.join(HERE, "ui", "index.html"), js_api=api,
                                width=w, height=h, min_size=(int(900 * k), int(600 * k)), frameless=True, easy_drag=False,
                                background_color="#120f0d")
    api._win = win
    win.events.shown += lambda: _style_window(win)
    webview.start(gui="edgechromium", debug=bool(os.environ.get("COVERFOLD_DEBUG")))


if __name__ == "__main__":
    main()
