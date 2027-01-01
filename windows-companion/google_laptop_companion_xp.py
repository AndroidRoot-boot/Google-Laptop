# -*- coding: utf-8 -*-
import json
import socket
import threading
import Tkinter as tk
import tkMessageBox
import platform
import BaseHTTPServer
import SocketServer
import ctypes
import struct

PORT = 47622
SRCCOPY = 0x00CC0020
DIB_RGB_COLORS = 0

def local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))
        return sock.getsockname()[0]
    except Exception:
        return "Unknown"
    finally:
        sock.close()

def device_info():
    manufacturer = "Unknown"
    model = platform.machine()
    try:
        import _winreg
        key = _winreg.OpenKey(_winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\BIOS")
        manufacturer = _winreg.QueryValueEx(key, "SystemManufacturer")[0]
        model = _winreg.QueryValueEx(key, "SystemProductName")[0]
    except Exception:
        pass
    return {"name": socket.gethostname(), "manufacturer": manufacturer,
            "model": model, "os": platform.platform(), "ip": local_ip(),
            "port": PORT, "protocol": "google-laptop-companion/1"}

def capture_screen_bmp():
    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32),
            ("biHeight", ctypes.c_int32), ("biPlanes", ctypes.c_uint16),
            ("biBitCount", ctypes.c_uint16), ("biCompression", ctypes.c_uint32),
            ("biSizeImage", ctypes.c_uint32), ("biXPelsPerMeter", ctypes.c_int32),
            ("biYPelsPerMeter", ctypes.c_int32), ("biClrUsed", ctypes.c_uint32),
            ("biClrImportant", ctypes.c_uint32)
        ]
    class BITMAPINFO(ctypes.Structure):
        _fields_ = [("bmiHeader", BITMAPINFOHEADER),
                    ("bmiColors", ctypes.c_uint32 * 3)]

    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    width = user32.GetSystemMetrics(0)
    height = user32.GetSystemMetrics(1)
    if width <= 0 or height <= 0:
        raise Exception("Screen size unavailable")

    screen_dc = user32.GetDC(None)
    memory_dc = gdi32.CreateCompatibleDC(screen_dc)
    bitmap = gdi32.CreateCompatibleBitmap(screen_dc, width, height)
    old_bitmap = gdi32.SelectObject(memory_dc, bitmap)
    try:
        if not gdi32.BitBlt(memory_dc, 0, 0, width, height,
                            screen_dc, 0, 0, SRCCOPY):
            raise Exception("Screen capture failed")
        gdi32.SelectObject(memory_dc, old_bitmap)

        stride = (width * 3 + 3) & ~3
        image_size = stride * height
        info = BITMAPINFO()
        info.bmiHeader.biSize = 40
        info.bmiHeader.biWidth = width
        info.bmiHeader.biHeight = -height
        info.bmiHeader.biPlanes = 1
        info.bmiHeader.biBitCount = 24
        info.bmiHeader.biCompression = 0
        info.bmiHeader.biSizeImage = image_size
        pixels = ctypes.create_string_buffer(image_size)
        lines = gdi32.GetDIBits(memory_dc, bitmap, 0, height, pixels,
                                ctypes.byref(info), DIB_RGB_COLORS)
        if lines == 0:
            raise Exception("Could not read screen pixels")
        header = struct.pack("<2sIHHI", "BM", 54 + image_size, 0, 0, 54)
        dib = struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 24,
                          0, image_size, 0, 0, 0, 0)
        return header + dib + pixels.raw
    finally:
        gdi32.SelectObject(memory_dc, old_bitmap)
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(memory_dc)
        user32.ReleaseDC(None, screen_dc)

SCREEN_PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Google Laptop Screen</title>
<style>
body{margin:0;background:#101827;color:#fff;font-family:Arial,sans-serif;text-align:center}
header{padding:12px;background:#183b68;font-size:18px}
p{color:#d7e5f5;font-size:13px;margin:10px}
img{display:block;width:100%;height:auto;max-height:calc(100vh - 90px);object-fit:contain}
</style></head><body>
<header>Google Laptop — экран ноутбука</header>
<p>Трансляция активна. Чтобы остановить её, нажмите Stop Connect на ноутбуке.</p>
<img id="screen" alt="Экран ноутбука">
<script>
var picture=document.getElementById('screen');
function refreshScreen(){picture.src='/api/screen.bmp?t='+new Date().getTime();}
picture.onerror=function(){setTimeout(refreshScreen,1500);};
picture.onload=function(){setTimeout(refreshScreen,700);};
refreshScreen();
</script></body></html>"""

class ThreadedHTTPServer(SocketServer.ThreadingMixIn, BaseHTTPServer.HTTPServer):
    daemon_threads = True

class Handler(BaseHTTPServer.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/screen":
            body = SCREEN_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.startswith("/api/screen.bmp"):
            try:
                body = capture_screen_bmp()
                self.send_response(200)
                self.send_header("Content-Type", "image/bmp")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
            except Exception as error:
                self.send_error(500, str(error))
            return
        if self.path not in ("/api/info", "/api/health"):
            self.send_error(404)
            return
        data = {"status": "online"} if self.path.endswith("health") else device_info()
        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):
        pass

class App:
    def __init__(self, root):
        self.root = root
        self.server = None
        root.title("Google Laptop - Windows Companion")
        root.geometry("500x390")
        root.configure(bg="#eaf4ff")
        tk.Label(root, text="Google Laptop", font=("Arial", 22, "bold"),
                 fg="#123b70", bg="#eaf4ff").pack(pady=(18, 3))
        tk.Label(root, text="Windows XP Companion", font=("Arial", 11),
                 fg="#42658b", bg="#eaf4ff").pack()
        self.info = tk.Text(root, height=6, width=55, font=("Courier New", 10))
        self.info.pack(padx=18, pady=12)
        d = device_info()
        self.info.insert("1.0", "Computer: {0}\nManufacturer: {1}\nModel: {2}\nIP: {3}\nPort: {4}".format(
            d["name"], d["manufacturer"], d["model"], d["ip"], PORT))
        self.info.config(state="disabled")
        self.status = tk.Label(root, text="Server stopped", fg="#9b2c2c", bg="#eaf4ff")
        self.status.pack()
        self.button = tk.Button(root, text="Start Connect", command=self.toggle,
                                 bg="#1769d2", fg="white", font=("Arial", 11, "bold"))
        self.button.pack(pady=10)
        tk.Label(root, text="On the tablet open: http://{0}:{1}/screen".format(local_ip(), PORT),
                 bg="#eaf4ff", fg="#123b70").pack(pady=3)
        tk.Label(root, text="Screen is shared only while this connection is running.",
                 bg="#eaf4ff", fg="#52677e").pack(pady=3)
        root.protocol("WM_DELETE_WINDOW", self.close)
    def toggle(self):
        if self.server:
            self.stop()
            return
        try:
            self.server = ThreadedHTTPServer(("0.0.0.0", PORT), Handler)
            self.thread = threading.Thread(target=self.server.serve_forever)
            self.thread.daemon = True
            self.thread.start()
            self.status.config(text="Online: {0}:{1}".format(local_ip(), PORT), fg="#167443")
            self.button.config(text="Stop Connect", bg="#a83232")
        except Exception as error:
            self.server = None
            tkMessageBox.showerror("Error", str(error))
    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        self.status.config(text="Server stopped", fg="#9b2c2c")
        self.button.config(text="Start Connect", bg="#1769d2")
    def close(self):
        self.stop()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
