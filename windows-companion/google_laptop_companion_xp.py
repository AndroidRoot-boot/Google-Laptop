# -*- coding: utf-8 -*-
import json
import socket
import threading
import Tkinter as tk
import tkMessageBox
import platform
import BaseHTTPServer
import SocketServer

PORT = 47622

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

class ThreadedHTTPServer(SocketServer.ThreadingMixIn, BaseHTTPServer.HTTPServer):
    daemon_threads = True

class Handler(BaseHTTPServer.BaseHTTPRequestHandler):
    def do_GET(self):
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
        root.geometry("480x330")
        root.configure(bg="#eaf4ff")
        tk.Label(root, text="Google Laptop", font=("Arial", 22, "bold"),
                 fg="#123b70", bg="#eaf4ff").pack(pady=(18, 3))
        tk.Label(root, text="Windows XP Companion", font=("Arial", 11),
                 fg="#42658b", bg="#eaf4ff").pack()
        self.info = tk.Text(root, height=7, width=52, font=("Courier New", 10))
        self.info.pack(padx=18, pady=16)
        d = device_info()
        self.info.insert("1.0", "Computer: {0}\nManufacturer: {1}\nModel: {2}\nIP: {3}\nPort: {4}".format(
            d["name"], d["manufacturer"], d["model"], d["ip"], PORT))
        self.info.config(state="disabled")
        self.status = tk.Label(root, text="Server stopped", fg="#9b2c2c", bg="#eaf4ff")
        self.status.pack()
        self.button = tk.Button(root, text="Start connection", command=self.toggle,
                                 bg="#1769d2", fg="white", font=("Arial", 11, "bold"))
        self.button.pack(pady=12)
        tk.Label(root, text="Local network only. No remote commands or PC control.",
                 bg="#eaf4ff", fg="#52677e").pack()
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
            self.button.config(text="Stop connection", bg="#a83232")
        except Exception as e:
            self.server = None
            tkMessageBox.showerror("Error", str(e))
    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        self.status.config(text="Server stopped", fg="#9b2c2c")
        self.button.config(text="Start connection", bg="#1769d2")
    def close(self):
        self.stop()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
