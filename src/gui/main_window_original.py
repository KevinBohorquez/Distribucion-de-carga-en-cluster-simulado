"""
Aplicación principal del simulador de balanceo de carga
"""
import customtkinter as ctk
import os
import sys
from typing import Optional, List, Dict
from src.simulation.engine import SimulationEngine
from src.simulation.node import Node
from src.simulation.task import Task
from src.simulation.scenario_loader import ScenarioLoader, get_scenario_description
from src.algorithms.load_balancing import get_algorithm, ALGORITHMS


# Configuración de tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SimulatorApp(ctk.CTk):
    """Aplicación principal del simulador"""
    
    def __init__(self):
        super().__init__()
        
        # Configuración de la ventana
        self.title("Simulador de Distribución de Carga en Clúster")
        self.geometry("1400x900")
        
        # Colores del tema (similar al HTML)
        self.colors = {
            'bg_dark': '#111827',
            'bg_secondary': '#1f2937',
            'bg_tertiary': '#374151',
            'bg_hover': '#4b5563',
            'blue': '#3b82f6',
            'blue_hover': '#2563eb',
            'green': '#10b981',
            'green_hover': '#059669',
            'red': '#ef4444',
            'red_hover': '#dc2626',
            'gray': '#6b7280',
            'text_primary': '#ffffff',
            'text_secondary': '#d1d5db',
            'text_tertiary': '#9ca3af'
        }
        
        # Motor de simulación
        self.engine: Optional[SimulationEngine] = None
        self.scenario_loader: Optional[ScenarioLoader] = None
        
        # Variables de control
        self.simulation_running = False
        self.update_job = None
        
        # Modo actual (definido o personalizado)
        self.current_mode = "defined"  # "defined" o "custom"
        
        # Cargar escenarios
        self._load_scenarios()
        
        # Crear interfaz
        self._create_ui()
        
        # Configurar ventana
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _load_scenarios(self):
        """Carga los escenarios desde el archivo Excel"""
        try:
            data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 
                                     'escenarios_simulados_actualizado.xlsx')
            data_path = os.path.abspath(data_path)
            
            if not os.path.exists(data_path):
                # Buscar en rutas alternativas
                alt_path = os.path.join('data', 'escenarios_simulados_actualizado.xlsx')
                if os.path.exists(alt_path):
                    data_path = alt_path
                else:
                    raise FileNotFoundError(f"No se encontró el archivo de datos en: {data_path}")
            
            self.scenario_loader = ScenarioLoader(data_path)
            print(f"✓ Escenarios cargados desde: {data_path}")
            
        except Exception as e:
            print(f"Error al cargar escenarios: {e}")
            self.scenario_loader = None
    
    def _create_ui(self):
        """Crea la interfaz de usuario completa"""
        # Frame principal
        self.main_frame = ctk.CTkFrame(self, fg_color=self.colors['bg_dark'])
        self.main_frame.pack(fill="both", expand=True)
        
        # Crear vistas
        self._create_start_screen()
        self._create_defined_scenario_screen()
        self._create_custom_scenario_screen()
        
        # Mostrar pantalla de inicio
        self._show_start_screen()
    
    def _create_start_screen(self):
        """Crea la pantalla de inicio con selección de modo"""
        self.start_frame = ctk.CTkFrame(self.main_frame, fg_color=self.colors['bg_dark'])
        
        # Título principal
        title_label = ctk.CTkLabel(
            self.start_frame,
            text="Simulador de Distribución de Carga",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title_label.pack(pady=(100, 80))
        
        # Panel de selección
        selection_panel = ctk.CTkFrame(
            self.start_frame,
            fg_color=self.colors['bg_secondary'],
            corner_radius=15
        )
        selection_panel.pack(pady=20)
        
        selection_title = ctk.CTkLabel(
            selection_panel,
            text="Seleccione el Modo de Simulación",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.colors['text_primary']
        )
        selection_title.pack(pady=(30, 40), padx=50)
        
        # Botón para escenarios definidos
        btn_defined = ctk.CTkButton(
            selection_panel,
            text="Usar Escenarios Definidos",
            command=self._show_defined_screen,
            fg_color=self.colors['blue'],
            hover_color=self.colors['blue_hover'],
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            width=350,
            corner_radius=10
        )
        btn_defined.pack(pady=(0, 20), padx=50)
        
        # Botón para escenario personalizado
        btn_custom = ctk.CTkButton(
            selection_panel,
            text="Crear Escenario Personalizado",
            command=self._show_custom_screen,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            width=350,
            corner_radius=10
        )
        btn_custom.pack(pady=(0, 30), padx=50)
    
    def _create_defined_scenario_screen(self):
        """Crea la pantalla de escenarios definidos"""
        self.defined_frame = ctk.CTkFrame(self.main_frame, fg_color=self.colors['bg_dark'])
        
        # Título con botón de volver
        header_frame = ctk.CTkFrame(self.defined_frame, fg_color=self.colors['bg_dark'])
        header_frame.pack(fill="x", padx=20, pady=(10, 0))
        
        back_btn = ctk.CTkButton(
            header_frame,
            text="← Volver",
            command=self._show_start_screen,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=12),
            width=100,
            height=30
        )
        back_btn.pack(side="left")
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Simulador de Distribución de Carga",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title_label.pack(side="left", padx=(20, 0))
        
        # Contenedor con scroll
        scroll_container = ctk.CTkScrollableFrame(
            self.defined_frame,
            fg_color=self.colors['bg_dark']
        )
        scroll_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Configurar contenido
        self._create_defined_scenario_content(scroll_container)
    
    def _create_custom_scenario_screen(self):
        """Crea la pantalla de escenario personalizado"""
        self.custom_frame = ctk.CTkFrame(self.main_frame, fg_color=self.colors['bg_dark'])
        
        # Título con botón de volver
        header_frame = ctk.CTkFrame(self.custom_frame, fg_color=self.colors['bg_dark'])
        header_frame.pack(fill="x", padx=20, pady=(10, 0))
        
        back_btn = ctk.CTkButton(
            header_frame,
            text="← Volver",
            command=self._show_start_screen,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=12),
            width=100,
            height=30
        )
        back_btn.pack(side="left")
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Simulador de Distribución de Carga - Personalizado",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title_label.pack(side="left", padx=(20, 0))
        
        # Contenedor con scroll
        scroll_container = ctk.CTkScrollableFrame(
            self.custom_frame,
            fg_color=self.colors['bg_dark']
        )
        scroll_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Placeholder
        placeholder = ctk.CTkLabel(
            scroll_container,
            text="Modo personalizado en desarrollo...\n\nAquí podrás configurar:\n• Número de nodos y capacidades\n• Tipo de llegada de tareas\n• Distribución de tamaños",
            font=ctk.CTkFont(size=16),
            text_color=self.colors['text_secondary']
        )
        placeholder.pack(pady=100)
    
    def _show_start_screen(self):
        """Muestra la pantalla de inicio"""
        self.defined_frame.pack_forget()
        self.custom_frame.pack_forget()
        self.start_frame.pack(fill="both", expand=True)
    
    def _show_defined_screen(self):
        """Muestra la pantalla de escenarios definidos"""
        self.start_frame.pack_forget()
        self.custom_frame.pack_forget()
        self.defined_frame.pack(fill="both", expand=True)
    
    def _show_custom_screen(self):
        """Muestra la pantalla de escenario personalizado"""
        self.start_frame.pack_forget()
        self.defined_frame.pack_forget()
        self.custom_frame.pack(fill="both", expand=True)
    
    def _create_defined_scenario_content(self, parent):
        """Crea el contenido de la vista de escenarios definidos"""
        # Panel de configuración (más compacto)
        config_frame = ctk.CTkFrame(parent, fg_color=self.colors['bg_secondary'])
        config_frame.pack(fill="x", padx=10, pady=(10, 5))
    
    def _create_defined_scenario_content(self, parent):
        """Crea el contenido de la vista de escenarios definidos"""
        # Panel de configuración (más compacto)
        config_frame = ctk.CTkFrame(parent, fg_color=self.colors['bg_secondary'])
        config_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        config_title = ctk.CTkLabel(
            config_frame,
            text="Configuración de Escenarios Definidos",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.colors['text_primary']
        )
        config_title.pack(pady=(10, 10))
        
        # Frame para selectores (horizontal y compacto)
        selectors_frame = ctk.CTkFrame(config_frame, fg_color=self.colors['bg_tertiary'])
        selectors_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        selectors_frame.grid_columnconfigure(0, weight=1)
        selectors_frame.grid_columnconfigure(1, weight=1)
        
        # Selector de algoritmo (compacto)
        algo_label = ctk.CTkLabel(
            selectors_frame,
            text="Algoritmo",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.colors['text_secondary']
        )
        algo_label.grid(row=0, column=0, padx=15, pady=(10, 3), sticky="w")
        
        self.defined_algorithm_var = ctk.StringVar(value="round-robin")
        self.defined_algorithm_combo = ctk.CTkComboBox(
            selectors_frame,
            values=["round-robin", "least-loaded", "random", "weighted"],
            variable=self.defined_algorithm_var,
            fg_color=self.colors['bg_hover'],
            button_color=self.colors['blue'],
            button_hover_color=self.colors['blue_hover'],
            border_color=self.colors['gray'],
            width=250,
            height=30
        )
        self.defined_algorithm_combo.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="ew")
        
        # Selector de escenario (compacto)
        scenario_label = ctk.CTkLabel(
            selectors_frame,
            text="Escenario",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.colors['text_secondary']
        )
        scenario_label.grid(row=0, column=1, padx=15, pady=(10, 3), sticky="w")
        
        scenario_options = []
        if self.scenario_loader:
            scenarios = self.scenario_loader.get_available_scenarios()
            scenario_options = [f"{s}: {get_scenario_description(s)}" for s in scenarios]
        
        self.defined_scenario_var = ctk.StringVar(value=scenario_options[0] if scenario_options else "")
        self.defined_scenario_combo = ctk.CTkComboBox(
            selectors_frame,
            values=scenario_options,
            variable=self.defined_scenario_var,
            fg_color=self.colors['bg_hover'],
            button_color=self.colors['blue'],
            button_hover_color=self.colors['blue_hover'],
            border_color=self.colors['gray'],
            width=350,
            height=30
        )
        self.defined_scenario_combo.grid(row=1, column=1, padx=15, pady=(0, 10), sticky="ew")
        
        # Botones de control (compactos)
        buttons_frame = ctk.CTkFrame(config_frame, fg_color=self.colors['bg_tertiary'])
        buttons_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        self.defined_start_btn = ctk.CTkButton(
            buttons_frame,
            text="INICIAR",
            command=self._start_defined_simulation,
            fg_color=self.colors['red'],
            hover_color=self.colors['red_hover'],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            height=32
        )
        self.defined_start_btn.pack(side="left", padx=8, pady=10)
        
        self.defined_pause_btn = ctk.CTkButton(
            buttons_frame,
            text="PAUSAR",
            command=self._pause_defined_simulation,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            height=32,
            state="disabled"
        )
        self.defined_pause_btn.pack(side="left", padx=8, pady=10)
        
        self.defined_reset_btn = ctk.CTkButton(
            buttons_frame,
            text="RESET",
            command=self._reset_defined_simulation,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            height=32
        )
        self.defined_reset_btn.pack(side="left", padx=8, pady=10)
        
        self.defined_finish_btn = ctk.CTkButton(
            buttons_frame,
            text="FINALIZAR",
            command=self._finish_defined_simulation,
            fg_color=self.colors['green'],
            hover_color=self.colors['green_hover'],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            height=32,
            state="disabled"
        )
        self.defined_finish_btn.pack(side="left", padx=8, pady=10)
        
        # Visualización del clúster (más espacio)
        cluster_frame = ctk.CTkFrame(parent, fg_color=self.colors['bg_secondary'])
        cluster_frame.pack(fill="both", expand=True, padx=10, pady=(5, 5))
        
        cluster_title = ctk.CTkLabel(
            cluster_frame,
            text="Visualización del Clúster",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.colors['text_primary']
        )
        cluster_title.pack(pady=(8, 8))
        
        # Canvas para visualización de nodos (más alto)
        self.defined_cluster_canvas = ctk.CTkCanvas(
            cluster_frame,
            bg=self.colors['bg_tertiary'],
            highlightthickness=0,
            height=450
        )
        self.defined_cluster_canvas.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        
        # Bind para tooltip en hover
        self.defined_cluster_canvas.bind("<Motion>", self._on_canvas_hover)
        self.defined_cluster_canvas.bind("<Leave>", self._on_canvas_leave)
        
        # Variable para tooltip
        self.tooltip_id = None
        
        # Métricas en tiempo real (debajo del clúster)
        self._create_metrics_panel(parent, "defined")
        """Crea la interfaz para escenarios definidos"""
        # Panel de configuración
        config_frame = ctk.CTkFrame(self.tab_defined, fg_color=self.colors['bg_secondary'])
        config_frame.pack(fill="x", padx=20, pady=20)
        
        config_title = ctk.CTkLabel(
            config_frame,
            text="Configuración de Escenarios Definidos",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.colors['text_primary']
        )
        config_title.pack(pady=(10, 15))
        
        # Frame para selectores
        selectors_frame = ctk.CTkFrame(config_frame, fg_color=self.colors['bg_tertiary'])
        selectors_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Grid para selectores
        selectors_frame.grid_columnconfigure(0, weight=1)
        selectors_frame.grid_columnconfigure(1, weight=1)
        
        # Selector de algoritmo
        algo_label = ctk.CTkLabel(
            selectors_frame,
            text="Algoritmo",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_secondary']
        )
        algo_label.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="w")
        
        self.defined_algorithm_var = ctk.StringVar(value="round-robin")
        self.defined_algorithm_combo = ctk.CTkComboBox(
            selectors_frame,
            values=["round-robin", "least-loaded", "random", "weighted"],
            variable=self.defined_algorithm_var,
            fg_color=self.colors['bg_hover'],
            button_color=self.colors['blue'],
            button_hover_color=self.colors['blue_hover'],
            border_color=self.colors['gray'],
            width=300
        )
        self.defined_algorithm_combo.grid(row=1, column=0, padx=20, pady=(0, 15), sticky="ew")
        
        # Selector de escenario
        scenario_label = ctk.CTkLabel(
            selectors_frame,
            text="Escenario",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_secondary']
        )
        scenario_label.grid(row=0, column=1, padx=20, pady=(15, 5), sticky="w")
        
        scenario_options = []
        if self.scenario_loader:
            scenarios = self.scenario_loader.get_available_scenarios()
            scenario_options = [f"{s}: {get_scenario_description(s)}" for s in scenarios]
        
        self.defined_scenario_var = ctk.StringVar(value=scenario_options[0] if scenario_options else "")
        self.defined_scenario_combo = ctk.CTkComboBox(
            selectors_frame,
            values=scenario_options,
            variable=self.defined_scenario_var,
            fg_color=self.colors['bg_hover'],
            button_color=self.colors['blue'],
            button_hover_color=self.colors['blue_hover'],
            border_color=self.colors['gray'],
            width=400
        )
        self.defined_scenario_combo.grid(row=1, column=1, padx=20, pady=(0, 15), sticky="ew")
        
        # Botones de control
        buttons_frame = ctk.CTkFrame(config_frame, fg_color=self.colors['bg_tertiary'])
        buttons_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        self.defined_start_btn = ctk.CTkButton(
            buttons_frame,
            text="INICIAR",
            command=self._start_defined_simulation,
            fg_color=self.colors['red'],
            hover_color=self.colors['red_hover'],
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            height=35
        )
        self.defined_start_btn.pack(side="left", padx=10, pady=15)
        
        self.defined_pause_btn = ctk.CTkButton(
            buttons_frame,
            text="PAUSAR",
            command=self._pause_defined_simulation,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            height=35,
            state="disabled"
        )
        self.defined_pause_btn.pack(side="left", padx=10, pady=15)
        
        self.defined_reset_btn = ctk.CTkButton(
            buttons_frame,
            text="RESET",
            command=self._reset_defined_simulation,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            height=35
        )
        self.defined_reset_btn.pack(side="left", padx=10, pady=15)
        
        self.defined_finish_btn = ctk.CTkButton(
            buttons_frame,
            text="FINALIZAR",
            command=self._finish_defined_simulation,
            fg_color=self.colors['green'],
            hover_color=self.colors['green_hover'],
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            height=35,
            state="disabled"
        )
        self.defined_finish_btn.pack(side="left", padx=10, pady=15)
        
        # Visualización del clúster
        cluster_frame = ctk.CTkFrame(self.tab_defined, fg_color=self.colors['bg_secondary'])
        cluster_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        cluster_title = ctk.CTkLabel(
            cluster_frame,
            text="Visualización del Clúster",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.colors['text_primary']
        )
        cluster_title.pack(pady=(10, 10))
        
        # Canvas para visualización de nodos
        self.defined_cluster_canvas = ctk.CTkCanvas(
            cluster_frame,
            bg=self.colors['bg_tertiary'],
            highlightthickness=0,
            height=350
        )
        self.defined_cluster_canvas.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        
        # Métricas en tiempo real
        self._create_metrics_panel(self.tab_defined, "defined")
    
    
    def _on_canvas_hover(self, event):
        """Maneja el hover sobre el canvas para mostrar tooltips"""
        if not self.engine:
            return
        
        canvas = event.widget
        x, y = event.x, event.y
        
        # Buscar si hay una tarea bajo el cursor
        items = canvas.find_overlapping(x-2, y-2, x+2, y+2)
        
        task_found = False
        for item in items:
            tags = canvas.gettags(item)
            for tag in tags:
                if tag.startswith("task_"):
                    task_id = int(tag.split("_")[1])
                    
                    # Buscar la tarea en los nodos
                    for node in self.engine.nodes:
                        for task in node.tasks:
                            if task.id == task_id:
                                # Mostrar tooltip
                                self._show_tooltip(canvas, x, y, task)
                                task_found = True
                                break
                        if task_found:
                            break
                if task_found:
                    break
            if task_found:
                break
        
        if not task_found:
            self._hide_tooltip(canvas)
    
    def _on_canvas_leave(self, event):
        """Oculta el tooltip cuando el mouse sale del canvas"""
        self._hide_tooltip(event.widget)
    
    def _show_tooltip(self, canvas, x, y, task):
        """Muestra un tooltip con información de la tarea"""
        # Eliminar tooltip anterior
        self._hide_tooltip(canvas)
        
        # Crear texto del tooltip
        tooltip_text = f"ID: {task.id}\nTamaño: {task.total_work:.0f}\nRestante: {task.remaining_work:.0f}"
        
        # Crear rectángulo de fondo
        self.tooltip_id = canvas.create_rectangle(
            x + 10, y - 40, x + 150, y - 5,
            fill=self.colors['bg_dark'],
            outline=self.colors['text_secondary'],
            width=2,
            tags="tooltip"
        )
        
        # Crear texto
        canvas.create_text(
            x + 80, y - 22,
            text=tooltip_text,
            fill=self.colors['text_primary'],
            font=("Arial", 9, "bold"),
            tags="tooltip"
        )
    
    def _hide_tooltip(self, canvas):
        """Oculta el tooltip"""
        canvas.delete("tooltip")
        self.tooltip_id = None
    
    def _create_custom_scenario_tab(self):
        """Función deprecada - ahora se usa _create_custom_scenario_screen"""
        pass
    
    def _create_metrics_panel(self, parent, mode: str):
        """
        Crea el panel de métricas en tiempo real
        
        Args:
            parent: Widget padre
            mode: "defined" o "custom"
        """
        metrics_frame = ctk.CTkFrame(parent, fg_color=self.colors['bg_secondary'])
        metrics_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        metrics_title = ctk.CTkLabel(
            metrics_frame,
            text="Métricas en Tiempo Real",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.colors['text_primary']
        )
        metrics_title.pack(pady=(10, 15))
        
        # Grid para métricas
        metrics_grid = ctk.CTkFrame(metrics_frame, fg_color=self.colors['bg_tertiary'])
        metrics_grid.pack(fill="x", padx=20, pady=(0, 15))
        
        metrics = [
            ("Makespan (Tiempo)", f"{mode}_makespan"),
            ("Tareas Completadas", f"{mode}_completed"),
            ("Utilización CPU Media", f"{mode}_cpu"),
            ("Varianza de Carga", f"{mode}_variance"),
            ("Latencia Media", f"{mode}_latency")
        ]
        
        # Configurar grid
        for i in range(5):
            metrics_grid.grid_columnconfigure(i, weight=1)
        
        # Crear widgets de métricas
        for idx, (label_text, var_name) in enumerate(metrics):
            metric_box = ctk.CTkFrame(metrics_grid, fg_color=self.colors['bg_hover'])
            metric_box.grid(row=0, column=idx, padx=8, pady=15, sticky="ew")
            
            label = ctk.CTkLabel(
                metric_box,
                text=label_text,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=self.colors['text_secondary']
            )
            label.pack(pady=(8, 2))
            
            value_label = ctk.CTkLabel(
                metric_box,
                text="0.000000",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=self.colors['text_primary']
            )
            value_label.pack(pady=(2, 8))
            
            # Guardar referencia
            setattr(self, f"{var_name}_label", value_label)
    
    # ========== Métodos de control para escenarios definidos ==========
    
    def _start_defined_simulation(self):
        """Inicia la simulación con escenario definido"""
        if self.simulation_running:
            return
        
        try:
            # Obtener escenario seleccionado
            scenario_text = self.defined_scenario_var.get()
            scenario_name = scenario_text.split(":")[0]
            
            # Obtener algoritmo seleccionado
            algorithm_name = self.defined_algorithm_var.get()
            
            # Cargar escenario
            if not self.scenario_loader:
                raise Exception("No se pudo cargar el archivo de escenarios")
            
            nodes, tasks = self.scenario_loader.load_scenario(scenario_name)
            algorithm = get_algorithm(algorithm_name)
            
            # Crear motor de simulación
            self.engine = SimulationEngine(nodes, algorithm)
            self.engine.load_tasks(tasks)
            self.engine.start()
            
            self.simulation_running = True
            self.current_mode = "defined"
            
            # Actualizar interfaz
            self.defined_start_btn.configure(state="disabled")
            self.defined_pause_btn.configure(state="normal")
            self.defined_finish_btn.configure(state="normal")
            self.defined_algorithm_combo.configure(state="disabled")
            self.defined_scenario_combo.configure(state="disabled")
            
            # Iniciar actualización
            self._update_simulation()
            
            print(f"✓ Simulación iniciada: {scenario_name} con {algorithm_name}")
            
        except Exception as e:
            print(f"Error al iniciar simulación: {e}")
            self._show_error_dialog("Error", f"No se pudo iniciar la simulación:\n{e}")
    
    def _pause_defined_simulation(self):
        """Pausa o reanuda la simulación"""
        if not self.engine:
            return
        
        if self.engine.is_paused:
            # Reanudar
            self.engine.resume()
            self.defined_pause_btn.configure(text="PAUSAR")
        else:
            # Pausar
            self.engine.pause()
            self.defined_pause_btn.configure(text="CONTINUAR")
    
    def _reset_defined_simulation(self):
        """Reinicia la simulación"""
        if self.engine:
            self.engine.reset()
        
        self.simulation_running = False
        
        if self.update_job:
            self.after_cancel(self.update_job)
            self.update_job = None
        
        # Resetear interfaz
        self.defined_start_btn.configure(state="normal")
        self.defined_pause_btn.configure(state="disabled", text="PAUSAR")
        self.defined_finish_btn.configure(state="disabled")
        self.defined_algorithm_combo.configure(state="normal")
        self.defined_scenario_combo.configure(state="normal")
        
        # Limpiar visualización
        self.defined_cluster_canvas.delete("all")
        
        # Resetear métricas
        self._update_metrics_display("defined", {
            'makespan': 0,
            'completed_count': 0,
            'total_tasks': 0,
            'avg_cpu_utilization': 0,
            'load_variance': 0,
            'avg_latency': 0
        })
        
        print("✓ Simulación reiniciada")
    
    def _finish_defined_simulation(self):
        """Finaliza la simulación y muestra resultados"""
        if not self.engine:
            return
        
        # Detener simulación
        self.engine.stop()
        self.simulation_running = False
        
        if self.update_job:
            self.after_cancel(self.update_job)
            self.update_job = None
        
        # Obtener métricas finales
        metrics = self.engine.get_metrics()
        
        # Mostrar diálogo con resultados
        self._show_results_dialog(metrics)
        
        # Actualizar botones
        self.defined_start_btn.configure(state="disabled")
        self.defined_pause_btn.configure(state="disabled")
        self.defined_finish_btn.configure(state="disabled")
    
    def _update_simulation(self):
        """Actualiza la simulación (llamada periódica)"""
        if not self.simulation_running or not self.engine:
            return
        
        # Ejecutar paso de simulación
        continue_sim = self.engine.step()
        
        # Actualizar visualización
        if self.current_mode == "defined":
            self._update_cluster_visualization(self.defined_cluster_canvas)
            metrics = self.engine.get_metrics()
            self._update_metrics_display("defined", metrics)
        
        # Continuar actualizando si la simulación sigue
        if continue_sim and self.simulation_running:
            self.update_job = self.after(50, self._update_simulation)  # 50ms = 20 FPS
        else:
            # Simulación terminada automáticamente
            if self.simulation_running:
                self.simulation_running = False
                print("✓ Simulación completada")
                self._finish_defined_simulation()
    
    def _update_cluster_visualization(self, canvas: ctk.CTkCanvas):
        """
        Actualiza la visualización del clúster
        
        Args:
            canvas: Canvas donde dibujar
        """
        if not self.engine:
            return
        
        canvas.delete("all")
        
        state = self.engine.get_state()
        nodes = state['nodes']
        
        if not nodes:
            return
        
        # Dimensiones
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width = 1000
            canvas_height = 450
        
        num_nodes = len(nodes)
        node_spacing = 30
        node_width = min(120, (canvas_width - (num_nodes + 1) * node_spacing) // num_nodes)
        node_height = 350
        
        # Detectar si es heterogéneo
        capacities = [n['capacity'] for n in nodes]
        is_heterogeneous = len(set(capacities)) > 1
        
        # Dibujar cada nodo
        for idx, node in enumerate(nodes):
            # Ajustar ancho si es heterogéneo
            if is_heterogeneous:
                width = int(50 + (node['capacity'] / max(capacities)) * 90)
            else:
                width = node_width
            
            # Posición
            start_x = (canvas_width - (num_nodes * width + (num_nodes - 1) * node_spacing)) // 2
            x = start_x + idx * (width + node_spacing)
            y_bottom = canvas_height - 70
            y_top = y_bottom - node_height
            
            # Dibujar contenedor del nodo (rectángulo)
            canvas.create_rectangle(
                x, y_top, x + width, y_bottom,
                fill=self.colors['bg_hover'],
                outline=self.colors['gray'],
                width=2
            )
            
            # Dibujar tareas
            pixels_per_work = 0.35  # Pixeles por unidad de trabajo
            current_y = y_bottom
            
            for task_idx, task in enumerate(node['tasks']):
                task_height = max(3, int(task['remaining'] * pixels_per_work))
                task_height = min(task_height, current_y - y_top)
                
                if task_height <= 0:
                    break
                
                # Color: verde para la que se está procesando, azul para las demás
                if task_idx == 0:
                    color = self.colors['green']
                else:
                    color = self.colors['blue']
                
                # Dibujar bloque de tarea con tag para tooltip
                canvas.create_rectangle(
                    x, current_y - task_height, x + width, current_y,
                    fill=color,
                    outline="",
                    tags=f"task_{task['id']}"
                )
                
                current_y -= task_height
            
            # Información del nodo (encima)
            cpu_usage = 100 if node['tasks_count'] > 0 else 0
            info_text = f"Nodo {node['id'] + 1}\n"
            info_text += f"Cap: {node['capacity']:.1f}\n"
            info_text += f"CPU: {cpu_usage}%\n"
            info_text += f"Carga: {int(node['current_load'])}"
            
            # Cuadro de información
            info_y = y_top - 65
            canvas.create_rectangle(
                x - 5, info_y, x + width + 5, y_top - 5,
                fill=self.colors['bg_hover'],
                outline=self.colors['gray'],
                width=1
            )
            
            canvas.create_text(
                x + width // 2, info_y + 30,
                text=info_text,
                fill=self.colors['text_primary'],
                font=("Arial", 9, "bold"),
                justify="center"
            )
    
    def _update_metrics_display(self, mode: str, metrics: Dict):
        """
        Actualiza las métricas en pantalla
        
        Args:
            mode: "defined" o "custom"
            metrics: Diccionario con métricas
        """
        # Makespan
        makespan_label = getattr(self, f"{mode}_makespan_label")
        makespan_label.configure(text=f"{metrics['makespan']:.6f} s")
        
        # Tareas completadas
        completed_label = getattr(self, f"{mode}_completed_label")
        completed_text = f"{metrics['completed_count']}/{metrics['total_tasks']}"
        completed_label.configure(text=completed_text)
        
        # CPU
        cpu_label = getattr(self, f"{mode}_cpu_label")
        cpu_label.configure(text=f"{metrics['avg_cpu_utilization']:.6f} %")
        
        # Varianza
        variance_label = getattr(self, f"{mode}_variance_label")
        variance_label.configure(text=f"{metrics['load_variance']:.6f}")
        
        # Latencia
        latency_label = getattr(self, f"{mode}_latency_label")
        latency_label.configure(text=f"{metrics['avg_latency']:.6f} s")
    
    def _show_results_dialog(self, metrics: Dict):
        """
        Muestra un diálogo con los resultados finales
        
        Args:
            metrics: Diccionario con métricas finales
        """
        # Crear ventana de diálogo
        dialog = ctk.CTkToplevel(self)
        dialog.title("Resultados de la Simulación")
        dialog.geometry("600x500")
        dialog.transient(self)
        dialog.grab_set()
        
        # Título
        title = ctk.CTkLabel(
            dialog,
            text="📊 Resultados Finales de la Simulación",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title.pack(pady=(20, 30))
        
        # Frame para resultados
        results_frame = ctk.CTkFrame(dialog, fg_color=self.colors['bg_secondary'])
        results_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        # Crear etiquetas de resultados
        results = [
            ("⏱️ Makespan (Tiempo Total)", f"{metrics['makespan']:.6f} segundos"),
            ("✅ Tareas Completadas", f"{metrics['completed_count']} / {metrics['total_tasks']}"),
            ("💻 Utilización CPU Media", f"{metrics['avg_cpu_utilization']:.6f} %"),
            ("📊 Varianza de Carga", f"{metrics['load_variance']:.6f}"),
            ("⚡ Latencia Media", f"{metrics['avg_latency']:.6f} segundos")
        ]
        
        for label_text, value_text in results:
            result_box = ctk.CTkFrame(results_frame, fg_color=self.colors['bg_tertiary'])
            result_box.pack(fill="x", padx=20, pady=10)
            
            label = ctk.CTkLabel(
                result_box,
                text=label_text,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=self.colors['text_secondary'],
                anchor="w"
            )
            label.pack(padx=15, pady=(10, 2), anchor="w")
            
            value = ctk.CTkLabel(
                result_box,
                text=value_text,
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color=self.colors['text_primary'],
                anchor="w"
            )
            value.pack(padx=15, pady=(2, 10), anchor="w")
        
        # Botón para cerrar
        close_btn = ctk.CTkButton(
            dialog,
            text="Cerrar",
            command=dialog.destroy,
            fg_color=self.colors['blue'],
            hover_color=self.colors['blue_hover'],
            font=ctk.CTkFont(size=14, weight="bold"),
            width=150,
            height=40
        )
        close_btn.pack(pady=(0, 20))
        
        # Centrar ventana
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def _show_error_dialog(self, title: str, message: str):
        """
        Muestra un diálogo de error
        
        Args:
            title: Título del diálogo
            message: Mensaje de error
        """
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("500x250")
        dialog.transient(self)
        dialog.grab_set()
        
        # Título
        error_title = ctk.CTkLabel(
            dialog,
            text=f"❌ {title}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.colors['red']
        )
        error_title.pack(pady=(30, 20))
        
        # Mensaje
        error_msg = ctk.CTkLabel(
            dialog,
            text=message,
            font=ctk.CTkFont(size=13),
            text_color=self.colors['text_secondary'],
            wraplength=450
        )
        error_msg.pack(pady=(0, 30), padx=30)
        
        # Botón para cerrar
        close_btn = ctk.CTkButton(
            dialog,
            text="Cerrar",
            command=dialog.destroy,
            fg_color=self.colors['gray'],
            hover_color=self.colors['bg_hover'],
            font=ctk.CTkFont(size=14, weight="bold"),
            width=150
        )
        close_btn.pack(pady=(0, 20))
        
        # Centrar ventana
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def _on_closing(self):
        """Maneja el cierre de la aplicación"""
        if self.update_job:
            self.after_cancel(self.update_job)
        
        self.destroy()


def main():
    """Función principal para ejecutar la aplicación"""
    app = SimulatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()

