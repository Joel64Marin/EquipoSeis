import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import StringVar
import random
import matplotlib
matplotlib.use("TkAgg")  # Usar el backend de Tkinter para matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# -------------------- PALETA DE COLORES --------------------
# Define los colores que se usarán en toda la aplicación para mantener consistencia
PALETTE = {
    "bg": "#0B132B",        # Color de fondo principal
    "panel": "#1C2541",     # Color para paneles y barras
    "card": "#243B55",      # Color para tarjetas y contenedores
    "text": "#E0E6ED",      # Color para texto principal
    "muted": "#9AA7BD",     # Color para texto secundario
    "accent": "#3A86FF",    # Color de acento/énfasis
    "gain": "#2ECC71",      # Color para ganancias/positivo
    "loss": "#E74C3C",      # Color para pérdidas/negativo
    "grid": "#233140"       # Color para líneas de grid
}
FONT = ("Segoe UI", 10)     # Fuente principal de la aplicación
REFRESH_MS = 1000           # Intervalo de actualización en milisegundos (1 segundo)


# -------------------- CLASE PRINCIPAL DE LA APLICACIÓN --------------------
class BolsaDashboardApp:
    def __init__(self, root):
        # Configuración inicial de la ventana principal
        self.root = root
        self.root.title("Simulador de Bolsa - Dashboard Profesional")
        
        # Configurar para pantalla completa
        self._setup_fullscreen()
        
        self.root.configure(bg=PALETTE["bg"])
        
        # Variable para controlar el estado de la aplicación
        self.running = True

        # -------------------- DATOS INICIALES --------------------
        # Datos financieros iniciales del usuario
        self.saldo = 100000.0       # Saldo inicial del usuario
        self.moneda = "USD"         # Moneda principal
        self.tipo_cambio = 20.5     # Tipo de cambio inicial
        self.cartera = {}           # Diccionario para almacenar las acciones del usuario

        # Base de datos de acciones disponibles en NASDAQ
        self.acciones_nasdaq = {
            'AAPL': {'nombre': 'Apple Inc.', 'precio': 150.0},
            'MSFT': {'nombre': 'Microsoft', 'precio': 330.0},
            'TSLA': {'nombre': 'Tesla', 'precio': 180.0},
            'GOOGL': {'nombre': 'Alphabet', 'precio': 135.0},
            'AMZN': {'nombre': 'Amazon', 'precio': 145.0},
            'NVDA': {'nombre': 'NVIDIA', 'precio': 420.0},
            'META': {'nombre': 'Meta', 'precio': 295.0},
            'NFLX': {'nombre': 'Netflix', 'precio': 410.0}
        }

        # Base de datos de acciones disponibles en Bolsa Mexicana de Valores
        self.acciones_bmv = {
            'WALMEX': {'nombre': 'Walmart México', 'precio': 65.0},
            'AMX': {'nombre': 'América Móvil', 'precio': 15.5},
            'FEMSA': {'nombre': 'FEMSA', 'precio': 210.0},
            'CEMEX': {'nombre': 'CEMEX', 'precio': 12.8},
            'GFNORTE': {'nombre': 'Grupo Financiero Norte', 'precio': 145.0}
        }

        # Tipos de cambio de diferentes monedas vs MXN
        self.tipos_cambio = {
            'USD/MXN': 20.5, 'EUR/MXN': 22.3, 'JPY/MXN': 0.14,
            'GBP/MXN': 25.8, 'CAD/MXN': 15.3, 'BRL/MXN': 4.1, 'CNY/MXN': 3.2
        }

        # Inicializar histórico de precios para gráficos
        self.historico = {s: [v["precio"]] for s, v in {**self.acciones_nasdaq, **self.acciones_bmv}.items()}
        for k, v in self.tipos_cambio.items():
            self.historico[k] = [v]

        # Inicializar componentes de la interfaz
        self._config_style()        # Configurar estilos visuales
        self._build_layout()        # Construir la interfaz gráfica
        self._schedule_update()     # Iniciar actualizaciones automáticas

    def _setup_fullscreen(self):
        """Configura la ventana para pantalla completa con múltiples métodos de respaldo"""
        try:
            # Método 1: Atributo fullscreen (funciona en Windows/Linux)
            self.root.attributes('-fullscreen', True)
            self.fullscreen = True
        except:
            # Método 2: Usar geometry con resolución de pantalla
            try:
                width = self.root.winfo_screenwidth()
                height = self.root.winfo_screenheight()
                self.root.geometry(f"{width}x{height}+0+0")
                self.fullscreen = True
            except:
                # Método 3: Maximizar ventana como último recurso
                self.root.state('zoomed')
                self.fullscreen = False
        
        # Configurar eventos de teclado para controlar pantalla completa
        self.root.bind('<F11>', self.toggle_fullscreen)  # F11 alterna pantalla completa
        self.root.bind('<Escape>', self.exit_fullscreen) # Escape sale de pantalla completa
        self.root.protocol("WM_DELETE_WINDOW", self.safe_close)  # Manejar cierre de ventana

    def toggle_fullscreen(self, event=None):
        """Alternar entre modo pantalla completa y ventana normal"""
        if self.fullscreen:
            self.exit_fullscreen()
        else:
            self.enter_fullscreen()

    def enter_fullscreen(self):
        """Activar modo pantalla completa"""
        try:
            self.root.attributes('-fullscreen', True)
            self.fullscreen = True
        except:
            width = self.root.winfo_screenwidth()
            height = self.root.winfo_screenheight()
            self.root.geometry(f"{width}x{height}+0+0")
            self.fullscreen = True

    def exit_fullscreen(self, event=None):
        """Desactivar modo pantalla completa"""
        try:
            self.root.attributes('-fullscreen', False)
        except:
            self.root.geometry("1280x780")  # Tamaño por defecto
        self.fullscreen = False

    def safe_close(self):
        """Cerrar la aplicación de manera controlada, deteniendo todas las actualizaciones"""
        self.running = False  # Detener el loop de actualizaciones
        self.root.destroy()   # Cerrar ventana
        self.root.quit()      # Salir del mainloop

    # -------------------- CONFIGURACIÓN DE ESTILOS VISUALES --------------------
    def _config_style(self):
        """Configura los estilos visuales de todos los widgets de la aplicación"""
        style = ttk.Style()
        style.theme_use("clam")  # Usar tema 'clam' como base

        # Configurar estilos para diferentes tipos de frames
        style.configure("TFrame", background=PALETTE["bg"])
        style.configure("Card.TFrame", background=PALETTE["card"])
        style.configure("Topbar.TFrame", background=PALETTE["panel"])
        
        # Configurar estilos para labels
        style.configure("TLabel", background=PALETTE["bg"], foreground=PALETTE["text"], font=FONT)
        style.configure("SubHeader.TLabel", background=PALETTE["card"], foreground=PALETTE["text"], font=("Segoe UI", 11, "bold"))
        
        # Configurar estilos para botones
        style.configure("Accent.TButton", background=PALETTE["accent"], foreground="white", font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Accent.TButton", background=[("active", "#60A5FA")])  # Efecto hover
        style.configure("Buy.TButton", background=PALETTE["gain"], foreground="white", relief="flat")
        style.configure("Sell.TButton", background=PALETTE["loss"], foreground="white", relief="flat")
        
        # Configurar estilos para tablas (Treeview)
        style.configure("Treeview", background=PALETTE["card"], foreground=PALETTE["text"],
                        fieldbackground=PALETTE["card"], rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background=PALETTE["panel"], foreground=PALETTE["text"], font=("Segoe UI", 10, "bold"))

    # -------------------- CONSTRUCCIÓN DE LA INTERFAZ GRÁFICA --------------------
    def _build_layout(self):
        """Construye la estructura principal de la interfaz gráfica usando grid layout"""
        root = self.root
        # Configurar grid principal para que sea responsive
        root.grid_rowconfigure(1, weight=1)
        root.grid_columnconfigure(0, weight=1)

        # Barra superior con información del usuario
        topbar = ttk.Frame(root, style="Topbar.TFrame", height=64)
        topbar.grid(row=0, column=0, sticky="ew")
        self._build_topbar(topbar)

        # Área principal que contiene todos los componentes
        main = ttk.Frame(root, style="TFrame", padding=12)
        main.grid(row=1, column=0, sticky="nsew")
        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)

        # Sección superior: Gráfico + Órdenes
        upper = ttk.Frame(main, style="TFrame")
        upper.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        upper.grid_columnconfigure(0, weight=3)  # Gráfico ocupa 3 partes
        upper.grid_columnconfigure(1, weight=1)  # Órdenes ocupa 1 parte

        # Tarjeta del gráfico principal
        chart_card = ttk.Frame(upper, style="Card.TFrame", padding=10)
        chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self._build_chart_card(chart_card)

        # Tarjeta de órdenes simuladas
        orders_card = ttk.Frame(upper, style="Card.TFrame", padding=8)
        orders_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self._build_right_card(orders_card)

        # Sección media: Tablas de mercado (NASDAQ y BMV)
        lower = ttk.Frame(main, style="TFrame")
        lower.grid(row=1, column=0, sticky="nsew")
        lower.grid_columnconfigure(0, weight=1)
        lower.grid_columnconfigure(1, weight=1)

        # Tabla de acciones NASDAQ
        nasdaq_card = ttk.Frame(lower, style="Card.TFrame", padding=8)
        nasdaq_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        # Tabla de acciones BMV
        bmv_card = ttk.Frame(lower, style="Card.TFrame", padding=8)
        bmv_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self._build_market_table(nasdaq_card, "NASDAQ", self.acciones_nasdaq)
        self._build_market_table(bmv_card, "BMV", self.acciones_bmv)

        # Sección inferior: Operaciones + Cartera personal
        bottom = ttk.Frame(main, style="TFrame")
        bottom.grid(row=2, column=0, sticky="nsew", pady=(10, 0))
        bottom.grid_columnconfigure(0, weight=1)
        bottom.grid_columnconfigure(1, weight=1)
        
        # Tarjeta de operaciones de compra/venta
        ops_card = ttk.Frame(bottom, style="Card.TFrame", padding=8)
        ops_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        # Tarjeta de cartera personal
        cartera_card = ttk.Frame(bottom, style="Card.TFrame", padding=8)
        cartera_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self._build_operations(ops_card)
        self._build_cartera(cartera_card)

    def _build_topbar(self, parent):
        """Construye la barra superior con información del usuario y controles"""
        parent.columnconfigure(0, weight=1)
        
        # Título de la aplicación
        tk.Label(parent, text="Simulador de Bolsa Profesional", bg=PALETTE["panel"], 
                fg=PALETTE["text"], font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w", padx=12)
        
        # Contenedor para elementos del lado derecho
        right = ttk.Frame(parent, style="Topbar.TFrame")
        right.grid(row=0, column=1, sticky="e", padx=8)
        
        # Mostrar saldo actual
        tk.Label(right, text=f"Saldo: {self.saldo:,.2f} {self.moneda}", 
                bg=PALETTE["panel"], fg=PALETTE["text"]).pack(side="left", padx=8)
        
        # Mostrar tipo de cambio actual
        tk.Label(right, text=f"Tipo Cambio: {self.tipo_cambio:.2f}", 
                bg=PALETTE["panel"], fg=PALETTE["muted"]).pack(side="left", padx=8)

        # Selector de moneda
        self.var_moneda = StringVar(value=self.moneda)
        moneda_cb = ttk.Combobox(right, values=["MXN", "USD", "EUR"], width=6, textvariable=self.var_moneda)
        moneda_cb.pack(side="left", padx=6)
        moneda_cb.bind("<<ComboboxSelected>>", lambda e: setattr(self, "moneda", self.var_moneda.get()))
        
        # Botón para controlar pantalla completa
        fullscreen_text = "Salir Pant. Completa (F11)" if self.fullscreen else "Pant. Completa (F11)"
        self.fullscreen_btn = ttk.Button(right, text=fullscreen_text, style="Accent.TButton", 
                                       command=self.toggle_fullscreen)
        self.fullscreen_btn.pack(side="left", padx=6)
        
        # Botón para cerrar la aplicación
        ttk.Button(right, text="Cerrar (Esc)", style="Sell.TButton", 
                  command=self.safe_close).pack(side="left", padx=6)

    def _build_chart_card(self, parent):
        """Construye el área del gráfico interactivo con selector de símbolos"""
        # Título de la sección
        ttk.Label(parent, text="Gráfico principal", style="SubHeader.TLabel").pack(anchor="w")
        
        # Selector de símbolo para el gráfico
        self.var_symbol = StringVar(value=list(self.historico.keys())[0])
        combo = ttk.Combobox(parent, values=list(self.historico.keys()), width=16, textvariable=self.var_symbol)
        combo.pack(anchor="e", pady=5)
        combo.bind("<<ComboboxSelected>>", lambda e: self._draw_chart())

        # Configurar figura de matplotlib para el gráfico
        self.fig, self.ax = plt.subplots(figsize=(8, 4), dpi=80)
        self.fig.patch.set_facecolor(PALETTE["card"])  # Fondo de la figura
        self.ax.set_facecolor(PALETTE["card"])         # Fondo del área del gráfico
        self.ax.tick_params(colors=PALETTE["text"])    # Color de las marcas
        self.line, = self.ax.plot([], [], color=PALETTE["accent"], linewidth=2)
        self.ax.grid(color=PALETTE["grid"], linestyle="--", linewidth=0.5)  # Grid del gráfico

        # Integrar el gráfico de matplotlib en Tkinter
        self.canvas_chart = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas_chart.get_tk_widget().pack(fill="both", expand=True)

    def _build_right_card(self, parent):
        """Construye el panel de órdenes simuladas en tiempo real"""
        ttk.Label(parent, text="Órdenes Simuladas", style="SubHeader.TLabel").pack(anchor="w")
        
        # Configurar tabla de órdenes
        cols = ("Precio", "Cantidad", "Total")
        self.tree_orders = ttk.Treeview(parent, columns=cols, show="headings", height=10)
        
        # Configurar columnas de la tabla
        for c in cols:
            self.tree_orders.heading(c, text=c)
            self.tree_orders.column(c, anchor="center")
        
        self.tree_orders.pack(fill="both", expand=True, pady=(8, 0))

    def _build_market_table(self, parent, title, dataset):
        """Construye una tabla de mercado (NASDAQ o BMV) con acciones disponibles"""
        ttk.Label(parent, text=title, style="SubHeader.TLabel").pack(anchor="w")
        
        # Configurar columnas de la tabla
        cols = ("Símbolo", "Nombre", "Precio")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=10)
        
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, anchor="center")
        
        tree.pack(fill="both", expand=True, pady=(8, 0))
        
        # Llenar tabla con datos
        for s, v in dataset.items():
            tree.insert("", "end", values=(s, v["nombre"], f"{v['precio']:.2f}"))
        
        # Guardar referencia a la tabla para actualizaciones
        if title == "NASDAQ": 
            self.tree_nasdaq = tree
        else: 
            self.tree_bmv = tree

    def _build_operations(self, parent):
        """Construye el panel de operaciones de compra y venta"""
        ttk.Label(parent, text="Operaciones", style="SubHeader.TLabel").pack(anchor="w")
        
        # Frame para controles de operaciones
        f = ttk.Frame(parent)
        f.pack(fill="x", pady=8)
        
        # Campo para símbolo de la acción
        ttk.Label(f, text="Símbolo:").grid(row=0, column=0, padx=6, pady=6)
        self.entry_symbol = ttk.Entry(f, width=12)
        self.entry_symbol.grid(row=0, column=1, padx=6)
        
        # Campo para cantidad de acciones
        ttk.Label(f, text="Cantidad:").grid(row=0, column=2, padx=6)
        self.entry_qty = ttk.Entry(f, width=10)
        self.entry_qty.grid(row=0, column=3, padx=6)
        
        # Botones de compra y venta
        ttk.Button(f, text="Comprar", style="Buy.TButton", command=self._comprar).grid(row=0, column=4, padx=6)
        ttk.Button(f, text="Vender", style="Sell.TButton", command=self._vender).grid(row=0, column=5, padx=6)

    def _build_cartera(self, parent):
        """Construye el panel que muestra la cartera personal del usuario"""
        ttk.Label(parent, text="Mi Cartera", style="SubHeader.TLabel").pack(anchor="w")
        
        # Configurar tabla de cartera
        cols = ("Símbolo", "Cantidad", "Valor MXN")
        self.tree_cartera = ttk.Treeview(parent, columns=cols, show="headings", height=8)
        
        for c in cols:
            self.tree_cartera.heading(c, text=c)
            self.tree_cartera.column(c, anchor="center")
        
        self.tree_cartera.pack(fill="both", expand=True, pady=(8, 0))

    # -------------------- SISTEMA DE ACTUALIZACIONES AUTOMÁTICAS --------------------
    def _schedule_update(self):
        """Programa las actualizaciones periódicas de datos e interfaz"""
        if self.running:  # Solo ejecutar si la aplicación está activa
            self._update_data()    # Actualizar datos de mercado
            self._refresh_ui()     # Refrescar interfaz
            # Programar próxima actualización
            self.root.after(REFRESH_MS, self._schedule_update)

    def _update_data(self):
        """Actualiza los precios de acciones y tipos de cambio simulando volatilidad del mercado"""
        # Actualizar precios de acciones NASDAQ y BMV
        for d in (self.acciones_nasdaq, self.acciones_bmv):
            for s, info in d.items():
                # Generar cambio aleatorio entre -3% y +3%
                change = random.uniform(-0.03, 0.03)
                info["precio"] = max(0.01, info["precio"] * (1 + change))
                # Agregar nuevo precio al histórico
                self.historico[s].append(info["precio"])
                # Mantener solo los últimos 240 puntos (4 minutos si se actualiza cada segundo)
                if len(self.historico[s]) > 240: 
                    self.historico[s].pop(0)
        
        # Actualizar tipos de cambio
        for k in list(self.tipos_cambio.keys()):
            self.tipos_cambio[k] *= (1 + random.uniform(-0.015, 0.015))
            self.historico[k].append(self.tipos_cambio[k])
            if len(self.historico[k]) > 240: 
                self.historico[k].pop(0)
        
        # Generar órdenes simuladas aleatorias
        for i in self.tree_orders.get_children():
            self.tree_orders.delete(i)  # Limpiar órdenes anteriores
        
        for i in range(12):
            price = round(300 + random.uniform(-40, 40), 2)
            qty = round(random.uniform(0.01, 2.0), 4)
            self.tree_orders.insert("", "end", values=(f"{price:.2f}", qty, f"{price * qty:.2f}"))

    def _refresh_ui(self):
        """Actualiza todos los elementos de la interfaz con los datos más recientes"""
        # Actualizar tablas de mercado (NASDAQ y BMV)
        for t, d in ((self.tree_nasdaq, self.acciones_nasdaq), (self.tree_bmv, self.acciones_bmv)):
            for i in t.get_children(): 
                t.delete(i)  # Limpiar tabla
            for s, info in d.items():
                # Insertar nuevos datos
                t.insert("", "end", values=(s, info["nombre"], f"{info['precio']:.2f}"))
        
        # Actualizar tabla de cartera personal
        for i in self.tree_cartera.get_children():
            self.tree_cartera.delete(i)
        for s, qty in self.cartera.items():
            price = self._get_price(s)
            # Calcular valor en MXN considerando tipo de cambio
            valor = price * qty * self.tipos_cambio.get("USD/MXN", 1)
            self.tree_cartera.insert("", "end", values=(s, qty, f"{valor:,.2f}"))
        
        # Redibujar el gráfico con datos actualizados
        self._draw_chart()

    # -------------------- FUNCIONES DE LÓGICA DE NEGOCIO --------------------
    def _get_price(self, s):
        """Obtiene el precio actual de una acción por su símbolo"""
        return self.acciones_nasdaq.get(s, self.acciones_bmv.get(s, {"precio": 0}))["precio"]

    def _draw_chart(self):
        """Dibuja o actualiza el gráfico con el histórico del símbolo seleccionado"""
        sym = self.var_symbol.get()
        data = self.historico.get(sym, [])
        
        # Limpiar y configurar el gráfico
        self.ax.clear()
        x = range(len(data))
        self.ax.plot(x, data, color=PALETTE["accent"], linewidth=1.8)
        # Área sombreada bajo la curva
        self.ax.fill_between(x, data, color=PALETTE["accent"], alpha=0.08)
        
        # Configuración visual del gráfico
        self.ax.set_facecolor(PALETTE["card"])
        self.ax.tick_params(colors=PALETTE["text"])
        self.ax.grid(color=PALETTE["grid"], linestyle="--", linewidth=0.4)
        self.ax.set_title(f"Evolución: {sym}", color=PALETTE["text"])
        
        # Redibujar el canvas
        self.canvas_chart.draw()

    def _comprar(self):
        """Ejecuta una operación de compra de acciones"""
        s = self.entry_symbol.get().strip().upper()  # Símbolo en mayúsculas
        try:
            qty = float(self.entry_qty.get())  # Cantidad a comprar
        except:
            messagebox.showerror("Error", "Cantidad inválida")
            return
        
        # Validaciones básicas
        if s == "" or qty <= 0:
            messagebox.showerror("Error", "Símbolo o cantidad inválida")
            return
        
        price = self._get_price(s)
        total = price * qty
        
        # Verificar si hay saldo suficiente
        if total > self.saldo:
            messagebox.showerror("Saldo insuficiente", "No tienes suficiente saldo")
            return
        
        # Ejecutar la compra
        self.saldo -= total
        self.cartera[s] = self.cartera.get(s, 0) + qty  # Agregar a cartera
        
        messagebox.showinfo("Compra OK", f"Compraste {qty} de {s}")
        self._refresh_ui()  # Actualizar interfaz

    def _vender(self):
        """Ejecuta una operación de venta de acciones"""
        s = self.entry_symbol.get().strip().upper()
        try:
            qty = float(self.entry_qty.get())
        except:
            messagebox.showerror("Error", "Cantidad inválida")
            return
        
        # Verificar que el usuario tenga las acciones que quiere vender
        if s not in self.cartera or self.cartera[s] < qty:
            messagebox.showerror("Error", "No tienes suficientes acciones")
            return
        
        price = self._get_price(s)
        total = price * qty
        
        # Ejecutar la venta
        self.saldo += total
        self.cartera[s] -= qty
        
        # Eliminar de cartera si ya no tiene acciones
        if self.cartera[s] <= 0: 
            del self.cartera[s]
        
        messagebox.showinfo("Venta OK", f"Vendiste {qty} de {s}")
        self._refresh_ui()  # Actualizar interfaz


# -------------------- PUNTO DE ENTRADA DE LA APLICACIÓN --------------------
if __name__ == "__main__":
    # Crear ventana principal de Tkinter
    root = tk.Tk()
    # Inicializar la aplicación
    app = BolsaDashboardApp(root)
    # Iniciar el loop principal de la aplicación
    root.mainloop()