import json
import socket
import threading
import tkinter as tk
from tkinter import messagebox
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import platform
import uuid

PORT = 47622

def local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))
        return sock.getsockname()[0]
    except OSError:
        return "Не удалось определить"
    finally:
        sock.close()

def device_info():
    manufacturer = "Unknown"
    model = platform.machine()
    if platform.system() == "Windows":
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\\DESCRIPTION\\System\\BIOS")
            manufacturer = winreg.QueryValueEx(key, "SystemManufacturer")[0]
            model = winreg.QueryValueEx(key, "SystemProductName")[0]
        except (OSError, ImportError):
            pass
    return {
        "name": socket.gethostname(),
        "manufacturer": manufacturer,
        "model": model,
        "os": platform.platform(),
        "ip": local_ip(),
        "port": PORT,
        "protocol": "google-laptop-companion/1"
    }

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/api/info", "/api/health"):
            self.send_error(404)
            return
        body = (json.dumps({"status": "online"} if self.path.endswith("health")
                           else device_info(), ensure_ascii=False)
                .encode("utf-8"))
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass

class CompanionApp:
    def __init__(self, root):
        self.root = root
        self.server = None
        self.thread = None
        root.title("Google Laptop — Windows Companion")
        root.geometry("500x350")
        root.minsize(440, 320)
        root.configure(bg="#eaf4ff")

        tk.Label(root, text="Google Laptop", font=("Segoe UI", 23, "bold"),
                 fg="#123b70", bg="#eaf4ff").pack(pady=(20, 2))
        tk.Label(root, text="Windows Companion", font=("Segoe UI", 11),
                 fg="#42658b", bg="#eaf4ff").pack()

        self.info = tk.Text(root, height=7, width=54, font=("Consolas", 10),
                            bg="white", fg="#17324d", relief="flat",
                            padx=12, pady=10)
        self.info.pack(padx=20, pady=18, fill="x")
        self.info.insert("1.0", self.format_info())
        self.info.configure(state="disabled")

        self.status = tk.Label(root, text="Сервер остановлен", font=("Segoe UI", 11),
                               fg="#9b2c2c", bg="#eaf4ff")
        self.status.pack(pady=3)

        self.button = tk.Button(root, text="Запустить подключение",
                                command=self.toggle, font=("Segoe UI", 12, "bold"),
                                bg="#1769d2", fg="white", activebackground="#0e55ae",
                                relief="flat", padx=22, pady=10)
        self.button.pack(pady=12)

        tk.Label(root, text="Работает только в вашей локальной сети. "
                 "Удалённые команды и управление ПК не включены.",
                 font=("Segoe UI", 8), fg="#52677e", bg="#eaf4ff",
                 wraplength=440).pack(pady=4)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def format_info(self):
        d = device_info()
        return (f"Компьютер: {d['name']}\n"
                f"Производитель: {d['manufacturer']}\n"
                f"Модель: {d['model']}\n"
                f"IP-адрес: {d['ip']}\n"
                f"Порт: {PORT}\n"
                f"Протокол: {d['protocol']}")

    def toggle(self):
        if self.server:
            self.stop()
        else:
            try:
                self.server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
                self.thread = threading.Thread(target=self.server.serve_forever,
                                               daemon=True)
                self.thread.start()
                self.status.config(text=f"Работает • {local_ip()}:{PORT}", fg="#167443")
                self.button.config(text="Остановить подключение", bg="#a83232")
            except OSError as exc:
                self.server = None
                messagebox.showerror("Не удалось запустить", str(exc))

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        self.status.config(text="Сервер остановлен", fg="#9b2c2c")
        self.button.config(text="Запустить подключение", bg="#1769d2")

    def close(self):
        self.stop()
        self.root.destroy()

if __name__ == "__main__":
    window = tk.Tk()
    CompanionApp(window)
    window.mainloop()
