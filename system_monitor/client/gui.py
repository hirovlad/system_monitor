import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import deque
import threading
import time
from .metrics_collector import MetricsCollector
from .network_sender import NetworkSender

class SystemMonitorGUI:
    def __init__(self, server_url="http://localhost:5000"):
        self.collector = MetricsCollector()
        self.sender = NetworkSender(server_url)
        self.interval = 2
        self.max_points = 60
        self.cpu_data = deque(maxlen=self.max_points)
        self.ram_data = deque(maxlen=self.max_points)
        self.time_data = deque(maxlen=self.max_points)
        self.running = True
        
        self.root = tk.Tk()
        self.root.title("Мониторинг системных ресурсов")
        self.root.geometry("800x600")
        self.setup_ui()
        
    def setup_ui(self):
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(fill=tk.X)
        
        ttk.Label(control_frame, text="Интервал опроса (1-10 сек):").pack(side=tk.LEFT, padx=5)
        self.interval_var = tk.StringVar(value=str(self.interval))
        self.interval_spinbox = ttk.Spinbox(control_frame, from_=1, to=10, textvariable=self.interval_var, width=5)
        self.interval_spinbox.pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Применить", command=self.update_interval).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(control_frame, text="Сервер:").pack(side=tk.LEFT, padx=(20,5))
        self.server_var = tk.StringVar(value="http://localhost:5000")
        self.server_entry = ttk.Entry(control_frame, textvariable=self.server_var, width=20)
        self.server_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Сменить сервер", command=self.update_server).pack(side=tk.LEFT, padx=5)
        
        self.status_label = ttk.Label(control_frame, text="🟢 Соединение активно", foreground="green")
        self.status_label.pack(side=tk.RIGHT, padx=10)
        
        values_frame = ttk.Frame(self.root, padding="10")
        values_frame.pack(fill=tk.X)
        self.cpu_label = ttk.Label(values_frame, text="CPU: 0%", font=('Arial', 16, 'bold'), foreground="red")
        self.cpu_label.pack(side=tk.LEFT, padx=20)
        self.ram_label = ttk.Label(values_frame, text="RAM: 0%", font=('Arial', 16, 'bold'), foreground="blue")
        self.ram_label.pack(side=tk.LEFT, padx=20)
        
        self.figure = Figure(figsize=(10, 5), dpi=100)
        self.ax_cpu = self.figure.add_subplot(211)
        self.ax_ram = self.figure.add_subplot(212)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.ax_cpu.set_ylabel('CPU %')
        self.ax_cpu.set_ylim(0, 100)
        self.ax_cpu.grid(True)
        self.ax_ram.set_ylabel('RAM %')
        self.ax_ram.set_ylim(0, 100)
        self.ax_ram.grid(True)
        self.ax_ram.set_xlabel('Секунд назад')
        
        self.update_metrics()
        
    def update_interval(self):
        try:
            new_interval = int(self.interval_var.get())
            if 1 <= new_interval <= 10:
                self.interval = new_interval
        except:
            pass
    
    def update_server(self):
        new_url = self.server_var.get()
        self.sender.set_server_url(new_url)
        messagebox.showinfo("Сервер", f"Сервер изменен на: {new_url}")
        
    def update_metrics(self):
        if not self.running:
            return
        cpu = self.collector.get_cpu_percent()
        ram = self.collector.get_ram_percent()
        current_time = time.time()
        
        self.cpu_data.append(cpu)
        self.ram_data.append(ram)
        self.time_data.append(current_time)
        
        threading.Thread(target=self.sender.send_metrics, args=(cpu, ram, current_time), daemon=True).start()
        
        self.cpu_label.config(text=f"CPU: {cpu:.1f}%")
        self.ram_label.config(text=f"RAM: {ram:.1f}%")
        
        if self.sender.is_connected():
            self.status_label.config(text="🟢 Соединение активно", foreground="green")
        else:
            self.status_label.config(text="🔴 Потеря связи с сервером", foreground="red")
        
        if len(self.time_data) > 1:
            times = [(t - self.time_data[-1]) for t in self.time_data]
            
            self.ax_cpu.clear()
            self.ax_cpu.plot(times, list(self.cpu_data), 'r-', linewidth=2)
            self.ax_cpu.fill_between(times, 0, list(self.cpu_data), alpha=0.3, color='red')
            self.ax_cpu.set_ylim(0, 100)
            self.ax_cpu.grid(True)
            self.ax_cpu.set_ylabel('CPU %')
            
            self.ax_ram.clear()
            self.ax_ram.plot(times, list(self.ram_data), 'b-', linewidth=2)
            self.ax_ram.fill_between(times, 0, list(self.ram_data), alpha=0.3, color='blue')
            self.ax_ram.set_ylim(0, 100)
            self.ax_ram.grid(True)
            self.ax_ram.set_ylabel('RAM %')
            self.ax_ram.set_xlabel('Секунд назад')
            
            self.canvas.draw()
        
        self.root.after(self.interval * 1000, self.update_metrics)
        
    def run(self):
        def on_closing():
            self.running = False
            self.root.destroy()
        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        self.root.mainloop()