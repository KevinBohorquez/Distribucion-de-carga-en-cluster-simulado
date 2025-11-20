"""
Aplicación principal del simulador - VERSIÓN 1.2 CORREGIDA FINAL
CON TODAS LAS CORRECCIONES Y MEJORAS DE VISUALIZACIÓN
"""
import customtkinter as ctk
import os
import sys
from typing import Optional, List, Dict
from src.simulation.engine import SimulationEngine
from src.simulation.node import Node
from src.simulation.task import Task
from src.simulation.scenario_loader import ScenarioLoader, get_scenario_description
from src.algorithms.load_balancing import get_algorithm

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SimulatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Simulador de Distribución de Carga en Clúster")
        self.geometry("1400x900")
        
        self.colors = {
            'bg_dark': '#111827', 'bg_secondary': '#1f2937', 'bg_tertiary': '#374151',
            'bg_hover': '#4b5563', 'blue': '#3b82f6', 'blue_hover': '#2563eb',
            'green': '#10b981', 'green_hover': '#059669', 'red': '#ef4444',
            'red_hover': '#dc2626', 'gray': '#6b7280', 'text_primary': '#ffffff',
            'text_secondary': '#d1d5db', 'text_tertiary': '#9ca3af', 
            'yellow': '#f59e0b', 'purple': '#8b5cf6'
        }
        
        self.engine = None
        self.scenario_loader = None
        self.simulation_running = False
        self.update_job = None
        self.current_mode = None
        self.custom_nodes = [Node(i, 2000) for i in range(5)]
        self.custom_tasks = []
        self.custom_num_tasks = 100
        
        # Configuración de llegada de tareas
        self.arrival_config = {
            'type': 'instant',  # 'instant', 'constant', 'peaks'
            'rate': 1.0,  # tareas por segundo (para constant)
            'intensity': 12,  # tareas por tick (para peaks)
            'duration': 10,  # segundos (para peaks)
            'num_peaks': 1  # cantidad de picos
        }
        
        self._load_scenarios()
        
        self.container = ctk.CTkFrame(self, fg_color=self.colors['bg_dark'])
        self.container.pack(fill="both", expand=True)
        
        self.start_view = None
        self.defined_view = None
        self.custom_view = None
        
        self._create_start_view()
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _load_scenarios(self):
        try:
            data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'escenarios_simulados_actualizado.xlsx')
            data_path = os.path.abspath(data_path)
            if not os.path.exists(data_path):
                data_path = os.path.join('data', 'escenarios_simulados_actualizado.xlsx')
            self.scenario_loader = ScenarioLoader(data_path)
            print(f"✓ Escenarios cargados desde: {data_path}")
        except Exception as e:
            print(f"Error: {e}")
            self.scenario_loader = None
    
    def _create_start_view(self):
        if self.start_view:
            self.start_view.destroy()
        self.start_view = ctk.CTkFrame(self.container, fg_color=self.colors['bg_dark'])
        self.start_view.pack(fill="both", expand=True)
        
        ctk.CTkLabel(self.start_view, text="Simulador de Distribución de Carga",
                    font=ctk.CTkFont(size=36, weight="bold")).pack(pady=(120, 60))
        
        selection = ctk.CTkFrame(self.start_view, fg_color=self.colors['bg_secondary'], corner_radius=15)
        selection.pack()
        
        ctk.CTkLabel(selection, text="Seleccione el Modo de Simulación",
                    font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(40, 50), padx=80)
        
        ctk.CTkButton(selection, text="Usar Escenarios Definidos", command=self._show_defined_view,
                     fg_color=self.colors['blue'], hover_color=self.colors['blue_hover'],
                     font=ctk.CTkFont(size=18, weight="bold"), height=60, width=400).pack(pady=(0, 25), padx=80)
        
        ctk.CTkButton(selection, text="Crear Escenario Personalizado", command=self._show_custom_view,
                     fg_color=self.colors['gray'], hover_color=self.colors['bg_hover'],
                     font=ctk.CTkFont(size=18, weight="bold"), height=60, width=400).pack(pady=(0, 40), padx=80)
    
    def _show_defined_view(self):
        if self.start_view:
            self.start_view.pack_forget()
        if self.custom_view:
            self.custom_view.pack_forget()
        if not self.defined_view:
            self._create_defined_view()
        self.defined_view.pack(fill="both", expand=True)
        self.current_mode = "defined"
    
    def _create_defined_view(self):
        self.defined_view = ctk.CTkFrame(self.container, fg_color=self.colors['bg_dark'])
        
        header = ctk.CTkFrame(self.defined_view, fg_color=self.colors['bg_dark'], height=50)
        header.pack(fill="x", padx=20, pady=(10, 0))
        header.pack_propagate(False)
        
        ctk.CTkButton(header, text="← Volver", command=self._show_start_view,
                     fg_color=self.colors['gray'], width=100, height=35).pack(side="left", pady=5)
        ctk.CTkLabel(header, text="Escenarios Definidos", font=ctk.CTkFont(size=26, weight="bold")).pack(side="left", padx=20)
        
        scroll = ctk.CTkScrollableFrame(self.defined_view, fg_color=self.colors['bg_dark'])
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # CONFIG
        config = ctk.CTkFrame(scroll, fg_color=self.colors['bg_secondary'], corner_radius=10)
        config.pack(fill="x", padx=10, pady=(5, 10))
        ctk.CTkLabel(config, text="Configuración", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(8, 8))
        
        selectors = ctk.CTkFrame(config, fg_color=self.colors['bg_tertiary'])
        selectors.pack(fill="x", padx=15, pady=(0, 8))
        selectors.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkLabel(selectors, text="Algoritmo", font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=0, padx=10, pady=(8, 2), sticky="w")
        self.def_algo_var = ctk.StringVar(value="round-robin")
        self.def_algo_combo = ctk.CTkComboBox(selectors, values=["round-robin", "least-loaded", "random", "weighted"],
                       variable=self.def_algo_var, height=28, width=220)
        self.def_algo_combo.grid(row=1, column=0, padx=10, pady=(0, 8), sticky="ew")
        
        ctk.CTkLabel(selectors, text="Escenario", font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=1, padx=10, pady=(8, 2), sticky="w")
        opts = []
        if self.scenario_loader:
            opts = [f"{s}: {get_scenario_description(s)}" for s in self.scenario_loader.get_available_scenarios()]
        self.def_scenario_var = ctk.StringVar(value=opts[0] if opts else "")
        self.def_scenario_combo = ctk.CTkComboBox(selectors, values=opts, variable=self.def_scenario_var, height=28, width=350)
        self.def_scenario_combo.grid(row=1, column=1, padx=10, pady=(0, 8), sticky="ew")
        
        buttons = ctk.CTkFrame(config, fg_color=self.colors['bg_tertiary'])
        buttons.pack(fill="x", padx=15, pady=(0, 8))
        
        self.def_start_btn = ctk.CTkButton(buttons, text="INICIAR", command=self._start_defined_sim,
                                          fg_color=self.colors['red'], width=90, height=30)
        self.def_start_btn.pack(side="left", padx=6, pady=8)
        self.def_pause_btn = ctk.CTkButton(buttons, text="PAUSAR", command=self._pause_defined_sim,
                                          fg_color=self.colors['gray'], width=90, height=30, state="disabled")
        self.def_pause_btn.pack(side="left", padx=6, pady=8)
        self.def_reset_btn = ctk.CTkButton(buttons, text="RESET", command=self._reset_defined_sim,
                                          fg_color=self.colors['gray'], width=90, height=30)
        self.def_reset_btn.pack(side="left", padx=6, pady=8)
        self.def_finish_btn = ctk.CTkButton(buttons, text="FINALIZAR", command=self._finish_defined_sim,
                                           fg_color=self.colors['green'], width=90, height=30, state="disabled")
        self.def_finish_btn.pack(side="left", padx=6, pady=8)
        
        # CLUSTER
        cluster = ctk.CTkFrame(scroll, fg_color=self.colors['bg_secondary'], corner_radius=10)
        cluster.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        ctk.CTkLabel(cluster, text="Visualización del Clúster", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(8, 8))
        
        self.def_canvas = ctk.CTkCanvas(cluster, bg=self.colors['bg_tertiary'], highlightthickness=0, height=500)
        self.def_canvas.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.def_canvas.bind("<Motion>", lambda e: self._on_hover(e, "defined"))
        self.def_canvas.bind("<Leave>", lambda e: self._hide_tooltip("defined"))
        
        # METRICAS
        metrics = ctk.CTkFrame(scroll, fg_color=self.colors['bg_secondary'], corner_radius=10)
        metrics.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkLabel(metrics, text="Métricas en Tiempo Real", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(8, 10))
        
        grid = ctk.CTkFrame(metrics, fg_color=self.colors['bg_tertiary'])
        grid.pack(fill="x", padx=15, pady=(0, 10))
        for i in range(5):
            grid.grid_columnconfigure(i, weight=1)
        
        for idx, (label, var) in enumerate([("Makespan\n(Tiempo)", "def_makespan"), ("Tareas\nCompletadas", "def_completed"),
                                           ("Utilización\nCPU Media", "def_cpu"), ("Varianza\nde Carga", "def_variance"),
                                           ("Latencia\nMedia", "def_latency")]):
            box = ctk.CTkFrame(grid, fg_color=self.colors['bg_hover'], corner_radius=8)
            box.grid(row=0, column=idx, padx=6, pady=10, sticky="nsew")
            ctk.CTkLabel(box, text=label, font=ctk.CTkFont(size=10, weight="bold")).pack(pady=(6, 2))
            lbl = ctk.CTkLabel(box, text="0.000000", font=ctk.CTkFont(size=15, weight="bold"))
            lbl.pack(pady=(2, 6))
            setattr(self, f"{var}_label", lbl)
    
    def _show_custom_view(self):
        if self.start_view:
            self.start_view.pack_forget()
        if self.defined_view:
            self.defined_view.pack_forget()
        if not self.custom_view:
            self._create_custom_view()
        self.custom_view.pack(fill="both", expand=True)
        self.current_mode = "custom"
    
    def _create_custom_view(self):
        self.custom_view = ctk.CTkFrame(self.container, fg_color=self.colors['bg_dark'])
        
        header = ctk.CTkFrame(self.custom_view, fg_color=self.colors['bg_dark'], height=50)
        header.pack(fill="x", padx=20, pady=(10, 0))
        header.pack_propagate(False)
        
        ctk.CTkButton(header, text="← Volver", command=self._show_start_view,
                     fg_color=self.colors['gray'], width=100, height=35).pack(side="left", pady=5)
        ctk.CTkLabel(header, text="Escenario Personalizado", font=ctk.CTkFont(size=26, weight="bold")).pack(side="left", padx=20)
        
        scroll = ctk.CTkScrollableFrame(self.custom_view, fg_color=self.colors['bg_dark'])
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # CONFIG
        config = ctk.CTkFrame(scroll, fg_color=self.colors['bg_secondary'], corner_radius=10)
        config.pack(fill="x", padx=10, pady=(5, 10))
        ctk.CTkLabel(config, text="Configuración", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(8, 8))
        
        grid = ctk.CTkFrame(config, fg_color=self.colors['bg_tertiary'])
        grid.pack(fill="x", padx=15, pady=(0, 8))
        grid.grid_columnconfigure((0, 1, 2), weight=1)
        
        ctk.CTkLabel(grid, text="Algoritmo", font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=0, padx=10, pady=(8, 2), sticky="w")
        self.cust_algo_var = ctk.StringVar(value="round-robin")
        ctk.CTkComboBox(grid, values=["round-robin", "least-loaded", "random", "weighted"],
                       variable=self.cust_algo_var, height=28).grid(row=1, column=0, padx=10, pady=(0, 8), sticky="ew")
        
        # NÚMERO DE TAREAS - FUERA DEL MODAL
        ctk.CTkLabel(grid, text="Número de Tareas", font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=1, padx=10, pady=(8, 2), sticky="w")
        self.num_tasks_entry = ctk.CTkEntry(grid, height=28)
        self.num_tasks_entry.insert(0, str(self.custom_num_tasks))
        self.num_tasks_entry.grid(row=1, column=1, padx=10, pady=(0, 8), sticky="ew")
        
        # Botones de configuración
        btn_frame = ctk.CTkFrame(grid, fg_color="transparent")
        btn_frame.grid(row=1, column=2, padx=10, pady=(0, 8), sticky="ew")
        
        ctk.CTkButton(btn_frame, text="⚙ Configurar Nodos", command=self._config_nodes_modal,
                     fg_color=self.colors['blue'], height=28).pack(fill="x", pady=2)
        ctk.CTkButton(btn_frame, text="⚙ Configurar Tareas", command=self._config_tasks_modal,
                     fg_color=self.colors['blue'], height=28).pack(fill="x", pady=2)
        ctk.CTkButton(btn_frame, text="⚙ Configurar Llegada", command=self._config_arrival_modal,
                     fg_color=self.colors['blue'], height=28).pack(fill="x", pady=2)
        
        buttons = ctk.CTkFrame(config, fg_color=self.colors['bg_tertiary'])
        buttons.pack(fill="x", padx=15, pady=(0, 8))
        
        self.cust_start_btn = ctk.CTkButton(buttons, text="INICIAR", command=self._start_custom_sim,
                                           fg_color=self.colors['red'], width=90, height=30)
        self.cust_start_btn.pack(side="left", padx=6, pady=8)
        self.cust_pause_btn = ctk.CTkButton(buttons, text="PAUSAR", command=self._pause_custom_sim,
                                           fg_color=self.colors['gray'], width=90, height=30, state="disabled")
        self.cust_pause_btn.pack(side="left", padx=6, pady=8)
        self.cust_reset_btn = ctk.CTkButton(buttons, text="RESET", command=self._reset_custom_sim,
                                           fg_color=self.colors['gray'], width=90, height=30)
        self.cust_reset_btn.pack(side="left", padx=6, pady=8)
        self.cust_finish_btn = ctk.CTkButton(buttons, text="FINALIZAR", command=self._finish_custom_sim,
                                            fg_color=self.colors['green'], width=90, height=30, state="disabled")
        self.cust_finish_btn.pack(side="left", padx=6, pady=8)
        
        # CLUSTER
        cluster = ctk.CTkFrame(scroll, fg_color=self.colors['bg_secondary'], corner_radius=10)
        cluster.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        ctk.CTkLabel(cluster, text="Visualización del Clúster", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(8, 8))
        
        self.cust_canvas = ctk.CTkCanvas(cluster, bg=self.colors['bg_tertiary'], highlightthickness=0, height=500)
        self.cust_canvas.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.cust_canvas.bind("<Motion>", lambda e: self._on_hover(e, "custom"))
        self.cust_canvas.bind("<Leave>", lambda e: self._hide_tooltip("custom"))
        
        # METRICAS
        metrics = ctk.CTkFrame(scroll, fg_color=self.colors['bg_secondary'], corner_radius=10)
        metrics.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkLabel(metrics, text="Métricas en Tiempo Real", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(8, 10))
        
        mgrid = ctk.CTkFrame(metrics, fg_color=self.colors['bg_tertiary'])
        mgrid.pack(fill="x", padx=15, pady=(0, 10))
        for i in range(5):
            mgrid.grid_columnconfigure(i, weight=1)
        
        for idx, (label, var) in enumerate([("Makespan\n(Tiempo)", "cust_makespan"), ("Tareas\nCompletadas", "cust_completed"),
                                           ("Utilización\nCPU Media", "cust_cpu"), ("Varianza\nde Carga", "cust_variance"),
                                           ("Latencia\nMedia", "cust_latency")]):
            box = ctk.CTkFrame(mgrid, fg_color=self.colors['bg_hover'], corner_radius=8)
            box.grid(row=0, column=idx, padx=6, pady=10, sticky="nsew")
            ctk.CTkLabel(box, text=label, font=ctk.CTkFont(size=10, weight="bold")).pack(pady=(6, 2))
            lbl = ctk.CTkLabel(box, text="0.000000", font=ctk.CTkFont(size=15, weight="bold"))
            lbl.pack(pady=(2, 6))
            setattr(self, f"{var}_label", lbl)
    
    def _config_nodes_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Configurar Nodos")
        modal.geometry("550x450")
        modal.transient(self)
        modal.grab_set()
        
        ctk.CTkLabel(modal, text="Configuración de Nodos", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        scroll = ctk.CTkScrollableFrame(modal, height=280)
        scroll.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        def refresh_list():
            for widget in scroll.winfo_children():
                widget.destroy()
            
            entries = []
            for node in self.custom_nodes:
                frame = ctk.CTkFrame(scroll, fg_color=self.colors['bg_tertiary'])
                frame.pack(fill="x", pady=5)
                
                ctk.CTkLabel(frame, text=f"Nodo {node.id + 1}", width=80).pack(side="left", padx=5)
                ctk.CTkLabel(frame, text="Capacidad:").pack(side="left", padx=5)
                entry = ctk.CTkEntry(frame, width=100)
                entry.insert(0, str(int(node.capacity)))
                entry.pack(side="left", padx=5)
                
                if len(self.custom_nodes) > 1:
                    def delete_node(n=node):
                        self.custom_nodes.remove(n)
                        for i, nd in enumerate(self.custom_nodes):
                            nd.id = i
                        refresh_list()
                    
                    ctk.CTkButton(frame, text="✕", width=30, height=28,
                                 fg_color=self.colors['red'], hover_color=self.colors['red_hover'],
                                 command=delete_node).pack(side="right", padx=5)
                
                entries.append((node, entry))
            
            return entries
        
        entries = refresh_list()
        
        def add_node():
            new_node = Node(len(self.custom_nodes), 2000)
            self.custom_nodes.append(new_node)
            refresh_list()
        
        def save():
            current_entries = []
            for widget in scroll.winfo_children():
                if isinstance(widget, ctk.CTkFrame):
                    for child in widget.winfo_children():
                        if isinstance(child, ctk.CTkEntry):
                            current_entries.append(child)
            
            for i, node in enumerate(self.custom_nodes):
                if i < len(current_entries):
                    try:
                        node.capacity = float(current_entries[i].get())
                    except:
                        pass
            modal.destroy()
        
        bf = ctk.CTkFrame(modal)
        bf.pack(fill="x", padx=20, pady=10)
        ctk.CTkButton(bf, text="+ Añadir Nodo", command=add_node, 
                     fg_color=self.colors['green'], hover_color=self.colors['green_hover']).pack(side="left", padx=5)
        ctk.CTkButton(bf, text="Guardar", command=save, 
                     fg_color=self.colors['blue'], hover_color=self.colors['blue_hover']).pack(side="right", padx=5)
    
    def _config_tasks_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Configurar Tareas")
        modal.geometry("450x400")
        modal.transient(self)
        modal.grab_set()
        
        ctk.CTkLabel(modal, text="Distribución de Tareas", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        form = ctk.CTkFrame(modal, fg_color=self.colors['bg_secondary'])
        form.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        ctk.CTkLabel(form, text="Distribución del Tamaño:", font=ctk.CTkFont(size=13, weight="bold")).pack(pady=(15, 5))
        dist_var = ctk.StringVar(value="Uniforme")
        dist_combo = ctk.CTkComboBox(form, values=["Uniforme", "Variable"], 
                                     variable=dist_var, state="readonly", width=250)
        dist_combo.pack(pady=(0, 15))
        
        inputs_frame = ctk.CTkFrame(form, fg_color=self.colors['bg_tertiary'])
        inputs_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        uniform_frame = ctk.CTkFrame(inputs_frame, fg_color="transparent")
        ctk.CTkLabel(uniform_frame, text="Tamaño de todas las tareas:").pack(pady=(10, 5))
        uniform_entry = ctk.CTkEntry(uniform_frame, width=200)
        uniform_entry.insert(0, "1000")
        uniform_entry.pack(pady=(0, 10))
        
        variable_frame = ctk.CTkFrame(inputs_frame, fg_color="transparent")
        ctk.CTkLabel(variable_frame, text="Tamaño Mínimo:").pack(pady=(10, 5))
        min_entry = ctk.CTkEntry(variable_frame, width=200)
        min_entry.insert(0, "100")
        min_entry.pack(pady=(0, 10))
        
        ctk.CTkLabel(variable_frame, text="Tamaño Máximo:").pack(pady=(5, 5))
        max_entry = ctk.CTkEntry(variable_frame, width=200)
        max_entry.insert(0, "2000")
        max_entry.pack(pady=(0, 10))
        
        def update_inputs(*args):
            uniform_frame.pack_forget()
            variable_frame.pack_forget()
            
            if dist_var.get() == "Uniforme":
                uniform_frame.pack(fill="x")
            else:
                variable_frame.pack(fill="x")
        
        dist_combo.configure(command=update_inputs)
        update_inputs()
        
        def generate():
            try:
                import random
                n = int(self.num_tasks_entry.get())
                self.custom_num_tasks = n
                
                self.custom_tasks = []
                
                # Generar arrival times según la configuración
                arrival_times = self._generate_arrival_times(n)
                
                if dist_var.get() == "Uniforme":
                    size = int(uniform_entry.get())
                    for i in range(n):
                        self.custom_tasks.append(Task(size, "normal", arrival_times[i]))
                else:
                    mn = int(min_entry.get())
                    mx = int(max_entry.get())
                    for i in range(n):
                        size = random.randint(mn, mx)
                        self.custom_tasks.append(Task(size, "normal", arrival_times[i]))
                
                modal.destroy()
                self._show_info("Tareas Configuradas", f"{n} tareas generadas correctamente")
            except Exception as e:
                self._show_error("Error", f"Error al generar: {e}")
        
        ctk.CTkButton(modal, text="Generar Tareas", command=generate, 
                     fg_color=self.colors['blue'], hover_color=self.colors['blue_hover'],
                     width=200, height=40).pack(pady=20)
    
    def _config_arrival_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Configurar Llegada de Tareas")
        modal.geometry("450x500")
        modal.transient(self)
        modal.grab_set()
        
        ctk.CTkLabel(modal, text="Configurar Llegada de Tareas", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        form = ctk.CTkFrame(modal, fg_color=self.colors['bg_secondary'])
        form.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        ctk.CTkLabel(form, text="Tipo de Llegada", font=ctk.CTkFont(size=13, weight="bold")).pack(pady=(15, 5))
        arrival_var = ctk.StringVar(value="Instantánea")
        arrival_combo = ctk.CTkComboBox(form, values=["Instantánea", "Constante", "Picos de Carga"], 
                                       variable=arrival_var, state="readonly", width=250)
        arrival_combo.pack(pady=(0, 15))
        
        config_frame = ctk.CTkFrame(form, fg_color=self.colors['bg_tertiary'])
        config_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        # Frame para llegada instantánea
        instant_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        ctk.CTkLabel(instant_frame, text="Todas las tareas llegan al tiempo 0\n(Asignación inmediata)", 
                    font=ctk.CTkFont(size=11), justify="center").pack(pady=15)
        
        constant_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        ctk.CTkLabel(constant_frame, text="Tareas por Segundo", 
                    font=ctk.CTkFont(size=12)).pack(pady=(10, 5))
        tasks_per_sec = ctk.CTkEntry(constant_frame, width=200)
        tasks_per_sec.insert(0, "20")
        tasks_per_sec.pack(pady=(0, 10))
        
        peaks_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        
        ctk.CTkLabel(peaks_frame, text="Intensidad (Tareas/Tick - 1 tick = 0.1s)", 
                    font=ctk.CTkFont(size=11)).pack(pady=(10, 5))
        intensity_entry = ctk.CTkEntry(peaks_frame, width=200)
        intensity_entry.insert(0, "12")
        intensity_entry.pack(pady=(0, 10))
        
        ctk.CTkLabel(peaks_frame, text="Duración del Pico: 10 s", 
                    font=ctk.CTkFont(size=11)).pack(pady=(5, 5))
        duration_slider = ctk.CTkSlider(peaks_frame, from_=1, to=30, width=250, number_of_steps=29)
        duration_slider.set(10)
        duration_slider.pack(pady=(0, 5))
        duration_label = ctk.CTkLabel(peaks_frame, text="10 s", font=ctk.CTkFont(size=10))
        duration_label.pack(pady=(0, 10))
        
        def update_duration_label(value):
            duration_label.configure(text=f"{int(value)} s")
        duration_slider.configure(command=update_duration_label)
        
        ctk.CTkLabel(peaks_frame, text="Cantidad de Picos", 
                    font=ctk.CTkFont(size=11)).pack(pady=(5, 5))
        peaks_entry = ctk.CTkEntry(peaks_frame, width=200)
        peaks_entry.insert(0, "1")
        peaks_entry.pack(pady=(0, 10))
        
        def update_config(*args):
            instant_frame.pack_forget()
            constant_frame.pack_forget()
            peaks_frame.pack_forget()
            
            if arrival_var.get() == "Instantánea":
                instant_frame.pack(fill="x")
            elif arrival_var.get() == "Constante":
                constant_frame.pack(fill="x")
            else:
                peaks_frame.pack(fill="x")
        
        arrival_combo.configure(command=update_config)
        update_config()
        
        def save_config():
            try:
                if arrival_var.get() == "Instantánea":
                    self.arrival_config = {'type': 'instant'}
                    self._show_info("Configuración Guardada", 
                                  "Llegada instantánea: Todas las tareas al tiempo 0")
                elif arrival_var.get() == "Constante":
                    rate = float(tasks_per_sec.get())
                    self.arrival_config = {
                        'type': 'constant',
                        'rate': rate
                    }
                    self._show_info("Configuración Guardada", 
                                  f"Llegada constante: {rate} tareas/segundo")
                else:
                    intensity = int(intensity_entry.get())
                    duration = int(duration_slider.get())
                    num_peaks = int(peaks_entry.get())
                    self.arrival_config = {
                        'type': 'peaks',
                        'intensity': intensity,
                        'duration': duration,
                        'num_peaks': num_peaks
                    }
                    self._show_info("Configuración Guardada", 
                                  f"Picos de carga:\n- Intensidad: {intensity} tareas/tick\n- Duración: {duration}s\n- Cantidad: {num_peaks}")
                modal.destroy()
            except Exception as e:
                self._show_error("Error", f"Error en configuración: {e}")
        
        ctk.CTkButton(modal, text="Guardar Configuración de Llegada", command=save_config,
                     fg_color=self.colors['blue'], hover_color=self.colors['blue_hover'],
                     width=250, height=40).pack(pady=20)
    
    def _generate_arrival_times(self, num_tasks):
        """Genera los tiempos de llegada según la configuración"""
        arrival_times = []
        
        if self.arrival_config['type'] == 'instant':
            # Todas las tareas llegan al tiempo 0
            arrival_times = [0.0] * num_tasks
            
        elif self.arrival_config['type'] == 'constant':
            # Llegada constante: distribuir uniformemente
            rate = self.arrival_config['rate']  # tareas por segundo
            interval = 1.0 / rate  # segundos entre tareas
            for i in range(num_tasks):
                arrival_times.append(i * interval)
                
        elif self.arrival_config['type'] == 'peaks':
            # Picos de carga
            intensity = self.arrival_config['intensity']  # tareas por tick (0.1s)
            duration = self.arrival_config['duration']  # segundos
            num_peaks = self.arrival_config['num_peaks']
            
            tasks_per_peak = num_tasks // num_peaks
            current_time = 0.0
            
            for peak in range(num_peaks):
                # Generar tareas para este pico
                for i in range(tasks_per_peak):
                    arrival_times.append(current_time + (i * 0.1 / intensity))
                
                # Espacio entre picos
                current_time += duration + 2.0  # 2 segundos de pausa entre picos
            
            # Tareas restantes
            remaining = num_tasks - len(arrival_times)
            for i in range(remaining):
                arrival_times.append(current_time + (i * 0.1 / intensity))
        
        return arrival_times
    
    def _show_start_view(self):
        if self.simulation_running:
            self._stop_simulation()
        if self.defined_view:
            self.defined_view.pack_forget()
        if self.custom_view:
            self.custom_view.pack_forget()
        self._create_start_view()
    
    def _start_defined_sim(self):
        if self.simulation_running:
            return
        try:
            # REINICIAR CONTADOR DE IDs AL INICIAR
            Task.reset_counter()
            
            scenario_text = self.def_scenario_var.get()
            scenario_name = scenario_text.split(":")[0]
            algo = self.def_algo_var.get()
            
            nodes, tasks = self.scenario_loader.load_scenario(scenario_name)
            algorithm = get_algorithm(algo)
            
            self.engine = SimulationEngine(nodes, algorithm)
            self.engine.load_tasks(tasks)
            self.engine.start()
            
            self.simulation_running = True
            self.current_mode = "defined"
            
            self.def_start_btn.configure(state="disabled")
            self.def_pause_btn.configure(state="normal")
            self.def_finish_btn.configure(state="normal")
            self.def_algo_combo.configure(state="disabled")
            self.def_scenario_combo.configure(state="disabled")
            
            self._update_simulation()
        except Exception as e:
            self._show_error("Error", str(e))
    
    def _pause_defined_sim(self):
        if not self.engine:
            return
        if self.engine.is_paused:
            self.engine.resume()
            self.def_pause_btn.configure(text="PAUSAR")
        else:
            self.engine.pause()
            self.def_pause_btn.configure(text="CONTINUAR")
    
    def _reset_defined_sim(self):
        self._stop_simulation()
        if self.engine:
            self.engine.reset()
        self.def_start_btn.configure(state="normal")
        self.def_pause_btn.configure(state="disabled", text="PAUSAR")
        self.def_finish_btn.configure(state="disabled")
        self.def_algo_combo.configure(state="normal")
        self.def_scenario_combo.configure(state="normal")
        self.def_canvas.delete("all")
        self._update_metrics("defined", {'makespan': 0, 'completed_count': 0, 'total_tasks': 0,
                                        'avg_cpu_utilization': 0, 'load_variance': 0, 'avg_latency': 0})
    
    def _finish_defined_sim(self):
        if not self.engine:
            return
        self.engine.stop()
        self._stop_simulation()
        self._show_results(self.engine.get_metrics())
        self.def_start_btn.configure(state="disabled")
        self.def_pause_btn.configure(state="disabled")
        self.def_finish_btn.configure(state="disabled")
    
    def _start_custom_sim(self):
        if self.simulation_running:
            return
        try:
            if not self.custom_nodes:
                raise Exception("Configura los nodos primero")
            if not self.custom_tasks:
                raise Exception("Configura las tareas primero")
            
            # REINICIAR CONTADOR DE IDs AL INICIAR
            Task.reset_counter()
            
            algo = self.cust_algo_var.get()
            algorithm = get_algorithm(algo)
            
            for node in self.custom_nodes:
                node.tasks = []
                node.total_processed = 0
                node.active_time = 0
            
            self.engine = SimulationEngine(self.custom_nodes, algorithm)
            self.engine.load_tasks(self.custom_tasks)
            self.engine.start()
            
            self.simulation_running = True
            self.current_mode = "custom"
            
            self.cust_start_btn.configure(state="disabled")
            self.cust_pause_btn.configure(state="normal")
            self.cust_finish_btn.configure(state="normal")
            
            self._update_simulation()
        except Exception as e:
            self._show_error("Error", str(e))
    
    def _pause_custom_sim(self):
        if not self.engine:
            return
        if self.engine.is_paused:
            self.engine.resume()
            self.cust_pause_btn.configure(text="PAUSAR")
        else:
            self.engine.pause()
            self.cust_pause_btn.configure(text="CONTINUAR")
    
    def _reset_custom_sim(self):
        self._stop_simulation()
        if self.engine:
            self.engine.reset()
        self.cust_start_btn.configure(state="normal")
        self.cust_pause_btn.configure(state="disabled", text="PAUSAR")
        self.cust_finish_btn.configure(state="disabled")
        self.cust_canvas.delete("all")
        self._update_metrics("custom", {'makespan': 0, 'completed_count': 0, 'total_tasks': 0,
                                       'avg_cpu_utilization': 0, 'load_variance': 0, 'avg_latency': 0})
    
    def _finish_custom_sim(self):
        if not self.engine:
            return
        self.engine.stop()
        self._stop_simulation()
        self._show_results(self.engine.get_metrics())
        self.cust_start_btn.configure(state="disabled")
        self.cust_pause_btn.configure(state="disabled")
        self.cust_finish_btn.configure(state="disabled")
    
    def _update_simulation(self):
        if not self.simulation_running or not self.engine:
            return
        cont = self.engine.step()
        if self.current_mode == "defined":
            self._update_viz(self.def_canvas)
            self._update_metrics("defined", self.engine.get_metrics())
        else:
            self._update_viz(self.cust_canvas)
            self._update_metrics("custom", self.engine.get_metrics())
        if cont and self.simulation_running:
            self.update_job = self.after(50, self._update_simulation)
        else:
            if self.simulation_running:
                self.simulation_running = False
                if self.current_mode == "defined":
                    self._finish_defined_sim()
                else:
                    self._finish_custom_sim()
    
    def _stop_simulation(self):
        self.simulation_running = False
        if self.update_job:
            self.after_cancel(self.update_job)
            self.update_job = None
    
    def _update_viz(self, canvas):
        """Visualización mejorada del cluster con mejor escalado"""
        if not self.engine:
            return
        canvas.delete("all")
        state = self.engine.get_state()
        nodes = state['nodes']
        if not nodes:
            return
        
        canvas.update_idletasks()
        w = canvas.winfo_width() or 1200
        h = canvas.winfo_height() or 500
        
        n = len(nodes)
        spacing = 35
        nw = min(130, (w - (n + 1) * spacing) // n)
        
        # Altura de la barra de nodo - AUMENTADA PARA MÁS ESPACIO
        nh = 350
        
        caps = [nd['capacity'] for nd in nodes]
        het = len(set(caps)) > 1
        
        tw = sum(int(50 + (nd['capacity'] / max(caps)) * 90) if het else nw for nd in nodes) + (n - 1) * spacing
        cx = (w - tw) // 2
        
        for node in nodes:
            width = int(50 + (node['capacity'] / max(caps)) * 90) if het else nw
            x = cx
            
            # AJUSTAR POSICIÓN VERTICAL - MÁS ABAJO PARA DAR ESPACIO A LA INFO
            yb = h - 50  # Antes era 80, ahora 50 para más espacio arriba
            yt = yb - nh
            
            # Dibujar el rectángulo del nodo
            canvas.create_rectangle(x, yt, x + width, yb, fill=self.colors['bg_hover'], 
                                  outline=self.colors['gray'], width=2)
            
            # CALCULAR ESCALA MEJORADA PARA VISUALIZAR MEJOR LAS TAREAS
            # Usar una escala logarítmica o adaptativa
            total_work = sum(task['remaining'] for task in node['tasks'])
            
            # Si hay mucho trabajo, usar escala reducida
            if total_work > nh * 3:
                scale_factor = nh * 2.5 / total_work
            else:
                scale_factor = 0.25  # Escala normal
            
            cy = yb
            tasks_shown = 0
            max_tasks_to_show = 20  # Límite de tareas a mostrar
            
            for ti, task in enumerate(node['tasks']):
                if tasks_shown >= max_tasks_to_show:
                    # Mostrar indicador de más tareas
                    remaining_tasks = len(node['tasks']) - tasks_shown
                    canvas.create_text(x + width // 2, cy - 15, 
                                     text=f"+{remaining_tasks} más", 
                                     fill=self.colors['yellow'], 
                                     font=("Arial", 8, "bold"))
                    break
                
                th = max(3, int(task['remaining'] * scale_factor))
                th = min(th, cy - yt - 5)  # Dejar espacio mínimo
                
                if th <= 0:
                    break
                
                # Color diferenciado
                if ti == 0:  # Tarea en ejecución
                    col = self.colors['green']
                elif ti < 5:  # Primeras en cola
                    col = self.colors['blue']
                else:  # Resto
                    col = self.colors['purple']
                
                canvas.create_rectangle(x, cy - th, x + width, cy, fill=col, 
                                      outline="", tags=f"task_{task['id']}")
                cy -= th
                tasks_shown += 1
            
            # Mostrar espacio libre disponible
            free_space = cy - yt
            if free_space > 10:
                canvas.create_text(x + width // 2, yt + free_space // 2,
                                 text="Espacio\nLibre", fill=self.colors['text_tertiary'],
                                 font=("Arial", 8), justify="center")
            
            # INFO DEL NODO - AHORA MÁS ABAJO Y CON MÁS ESPACIO
            cpu = 100 if node['tasks_count'] > 0 else 0
            info = f"Nodo {node['id'] + 1}\nCap: {node['capacity']:.0f}\nCPU: {cpu}%\nCarga: {int(node['current_load'])}"
            
            # POSICIÓN MÁS BAJA PARA LA INFO
            iy = yb + 10  # Debajo de la barra, no arriba
            info_height = 55
            
            canvas.create_rectangle(x - 5, iy, x + width + 5, iy + info_height, 
                                  fill=self.colors['bg_hover'], 
                                  outline=self.colors['gray'], width=1)
            canvas.create_text(x + width // 2, iy + info_height // 2, text=info, 
                             fill=self.colors['text_primary'], 
                             font=("Arial", 9, "bold"), justify="center")
            
            cx += width + spacing
    
    def _on_hover(self, event, mode):
        if not self.engine:
            return
        canvas = event.widget
        x, y = event.x, event.y
        items = canvas.find_overlapping(x-2, y-2, x+2, y+2)
        found = False
        for item in items:
            for tag in canvas.gettags(item):
                if tag.startswith("task_"):
                    tid = int(tag.split("_")[1])
                    for node in self.engine.nodes:
                        for task in node.tasks:
                            if task.id == tid:
                                self._show_tip(canvas, x, y, task)
                                found = True
                                break
                        if found:
                            break
                if found:
                    break
            if found:
                break
        if not found:
            self._hide_tooltip(mode)
    
    def _show_tip(self, canvas, x, y, task):
        canvas.delete("tooltip")
        txt = f"ID: {task.id}\nTamaño: {task.total_work:.0f}\nRestante: {task.remaining_work:.0f}"
        canvas.create_rectangle(x + 10, y - 45, x + 160, y - 5, fill=self.colors['bg_dark'],
                               outline=self.colors['text_secondary'], width=2, tags="tooltip")
        canvas.create_text(x + 85, y - 25, text=txt, fill=self.colors['text_primary'],
                          font=("Arial", 9, "bold"), tags="tooltip")
    
    def _hide_tooltip(self, mode):
        if mode == "defined" and hasattr(self, 'def_canvas'):
            self.def_canvas.delete("tooltip")
        elif mode == "custom" and hasattr(self, 'cust_canvas'):
            self.cust_canvas.delete("tooltip")
    
    def _update_metrics(self, mode, m):
        p = "def" if mode == "defined" else "cust"
        getattr(self, f"{p}_makespan_label").configure(text=f"{m['makespan']:.6f} s")
        getattr(self, f"{p}_completed_label").configure(text=f"{m['completed_count']}/{m['total_tasks']}")
        getattr(self, f"{p}_cpu_label").configure(text=f"{m['avg_cpu_utilization']:.6f} %")
        getattr(self, f"{p}_variance_label").configure(text=f"{m['load_variance']:.6f}")
        getattr(self, f"{p}_latency_label").configure(text=f"{m['avg_latency']:.6f} s")
    
    def _show_results(self, m):
        d = ctk.CTkToplevel(self)
        d.title("Resultados")
        d.geometry("600x500")
        d.transient(self)
        d.grab_set()
        
        ctk.CTkLabel(d, text="📊 Resultados Finales", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        
        rf = ctk.CTkFrame(d, fg_color=self.colors['bg_secondary'])
        rf.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        for lbl, val in [("⏱️ Makespan", f"{m['makespan']:.6f} s"), ("✅ Completadas", f"{m['completed_count']}/{m['total_tasks']}"),
                        ("💻 CPU", f"{m['avg_cpu_utilization']:.6f} %"), ("📊 Varianza", f"{m['load_variance']:.6f}"),
                        ("⚡ Latencia", f"{m['avg_latency']:.6f} s")]:
            box = ctk.CTkFrame(rf, fg_color=self.colors['bg_tertiary'])
            box.pack(fill="x", padx=20, pady=8)
            ctk.CTkLabel(box, text=lbl, font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(padx=15, pady=(8, 2), anchor="w")
            ctk.CTkLabel(box, text=val, font=ctk.CTkFont(size=17, weight="bold"), anchor="w").pack(padx=15, pady=(2, 8), anchor="w")
        
        ctk.CTkButton(d, text="Cerrar", command=d.destroy, fg_color=self.colors['blue'], width=150, height=40).pack(pady=20)
    
    def _show_error(self, title, msg):
        d = ctk.CTkToplevel(self)
        d.title(title)
        d.geometry("500x250")
        d.transient(self)
        d.grab_set()
        ctk.CTkLabel(d, text=f"❌ {title}", font=ctk.CTkFont(size=20, weight="bold"), text_color=self.colors['red']).pack(pady=30)
        ctk.CTkLabel(d, text=msg, font=ctk.CTkFont(size=13), wraplength=450).pack(pady=20, padx=30)
        ctk.CTkButton(d, text="Cerrar", command=d.destroy, fg_color=self.colors['gray'], width=150).pack(pady=20)
    
    def _show_info(self, title, msg):
        d = ctk.CTkToplevel(self)
        d.title(title)
        d.geometry("400x200")
        d.transient(self)
        d.grab_set()
        ctk.CTkLabel(d, text=f"ℹ️ {title}", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)
        ctk.CTkLabel(d, text=msg, font=ctk.CTkFont(size=13)).pack(pady=20, padx=30)
        ctk.CTkButton(d, text="OK", command=d.destroy, fg_color=self.colors['blue'], width=120).pack(pady=20)
    
    def _on_closing(self):
        self._stop_simulation()
        self.destroy()

def main():
    app = SimulatorApp()
    app.mainloop()

if __name__ == "__main__":
    main()
