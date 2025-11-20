"""
Motor de simulación del clúster
"""
import time
from typing import List, Dict, Optional
from src.simulation.node import Node
from src.simulation.task import Task
from src.algorithms.load_balancing import LoadBalancingAlgorithm


class SimulationEngine:
    """Motor que ejecuta la simulación del clúster"""
    
    def __init__(self, nodes: List[Node], algorithm: LoadBalancingAlgorithm):
        """
        Inicializa el motor de simulación
        
        Args:
            nodes: Lista de nodos del clúster
            algorithm: Algoritmo de balanceo a utilizar
        """
        self.nodes = nodes
        self.algorithm = algorithm
        
        # Estado de la simulación
        self.simulation_time = 0.0  # Tiempo en milisegundos
        self.pending_tasks = []  # Tareas esperando ser asignadas
        self.completed_tasks = []  # Tareas completadas
        self.all_generated_tasks = []  # Todas las tareas generadas
        
        # Control de ejecución
        self.is_running = False
        self.is_paused = False
        self.tick_rate = 100  # Milisegundos por tick (actualización)
        
        # Métricas
        self.metrics = {
            'makespan': 0.0,
            'completed_count': 0,
            'total_tasks': 0,
            'avg_cpu_utilization': 0.0,
            'load_variance': 0.0,
            'avg_latency': 0.0
        }
    
    def reset(self):
        """Reinicia la simulación"""
        self.simulation_time = 0.0
        self.pending_tasks = []
        self.completed_tasks = []
        self.all_generated_tasks = []
        self.is_running = False
        self.is_paused = False
        
        # Reiniciar nodos
        for node in self.nodes:
            node.tasks = []
            node.total_processed = 0
            node.active_time = 0
        
        # Reiniciar algoritmo
        self.algorithm.reset()
        
        # Reiniciar contador de tareas
        Task.reset_counter()
        
        self._update_metrics()
    
    def load_tasks(self, tasks: List[Task]):
        """
        Carga las tareas a procesar en la simulación
        
        Args:
            tasks: Lista de tareas a simular
        """
        self.all_generated_tasks = tasks.copy()
        self.pending_tasks = tasks.copy()
        self.metrics['total_tasks'] = len(tasks)
    
    def step(self) -> bool:
        """
        Ejecuta un paso de simulación
        
        Returns:
            True si la simulación continúa, False si terminó
        """
        if not self.is_running or self.is_paused:
            return True
        
        # Incrementar tiempo de simulación
        self.simulation_time += self.tick_rate
        
        # 1. Procesar tareas en los nodos
        for node in self.nodes:
            completed = node.process_tasks(self.tick_rate)
            
            # Marcar tareas completadas con el tiempo actual
            for task in completed:
                task.completion_time = self.simulation_time
                self.completed_tasks.append(task)
        
        # 2. Asignar tareas pendientes cuyo tiempo de llegada ya pasó
        tasks_to_assign = []
        remaining_tasks = []
        
        for task in self.pending_tasks:
            # Convertir arrival_time (en segundos) a milisegundos
            arrival_time_ms = task.arrival_time * 1000
            if arrival_time_ms <= self.simulation_time:
                tasks_to_assign.append(task)
            else:
                remaining_tasks.append(task)
        
        self.pending_tasks = remaining_tasks
        
        # Asignar una tarea por tick para evitar sobrecarga
        if tasks_to_assign:
            task = tasks_to_assign[0]
            node = self.algorithm.select_node(self.nodes, task)
            task.assigned_time = self.simulation_time
            task.assigned_node_id = node.id
            node.add_task(task)
            
            # Volver a añadir las tareas restantes
            if len(tasks_to_assign) > 1:
                self.pending_tasks = tasks_to_assign[1:] + self.pending_tasks
        
        # 3. Actualizar métricas
        self._update_metrics()
        
        # 4. Verificar si la simulación terminó
        all_tasks_arrived = len(self.pending_tasks) == 0
        all_nodes_idle = all(node.is_idle() for node in self.nodes)
        
        if all_tasks_arrived and all_nodes_idle:
            self.is_running = False
            return False
        
        return True
    
    def _update_metrics(self):
        """Actualiza las métricas de la simulación"""
        # Makespan: tiempo total transcurrido (desde la primera hasta la última tarea)
        self.metrics['makespan'] = self.simulation_time / 1000.0  # En segundos
        
        # Tareas completadas
        self.metrics['completed_count'] = len(self.completed_tasks)
        
        # Utilización promedio de CPU por nodo
        # A = (tiempo_ejecucion_nodo / Makespan) × 100%
        # B = (1/N) * Σ(A) donde N es el total de nodos
        if self.simulation_time > 0:
            N = len(self.nodes)
            makespan_ms = self.simulation_time  # en milisegundos
            
            # Calcular A para cada nodo (utilización individual en %)
            node_utilizations = []
            for node in self.nodes:
                A = (node.active_time / makespan_ms) * 100.0 if makespan_ms > 0 else 0
                node_utilizations.append(A)
            
            # Calcular B (promedio de todas las utilizaciones)
            B = sum(node_utilizations) / N if N > 0 else 0
            self.metrics['avg_cpu_utilization'] = B
            
            # Balance de carga (Varianza)
            # Varianza = (1/N) * Σ((A - B)²)
            # Menor varianza = mejor balance
            variance = sum((A - B) ** 2 for A in node_utilizations) / N if N > 0 else 0
            self.metrics['load_variance'] = variance
        else:
            self.metrics['avg_cpu_utilization'] = 0
            self.metrics['load_variance'] = 0
        
        # Latencia promedio de tareas
        # C = tiempo cuando la tarea termina - tiempo cuando la tarea llega
        # LatenciaPromedio = (1/M) * Σ(C) donde M es el número total de tareas
        if self.completed_tasks:
            M = len(self.completed_tasks)
            total_latency = sum(task.get_total_latency() for task in self.completed_tasks)
            self.metrics['avg_latency'] = (total_latency / M) / 1000.0  # En segundos
        else:
            self.metrics['avg_latency'] = 0
    
    def start(self):
        """Inicia la simulación"""
        self.is_running = True
        self.is_paused = False
    
    def pause(self):
        """Pausa la simulación"""
        self.is_paused = True
    
    def resume(self):
        """Reanuda la simulación"""
        self.is_paused = False
    
    def stop(self):
        """Detiene la simulación"""
        self.is_running = False
        self.is_paused = False
    
    def get_metrics(self) -> Dict:
        """Retorna las métricas actuales"""
        return self.metrics.copy()
    
    def get_state(self) -> Dict:
        """Retorna el estado actual de la simulación"""
        return {
            'time': self.simulation_time,
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'pending_tasks': len(self.pending_tasks),
            'completed_tasks': len(self.completed_tasks),
            'total_tasks': self.metrics['total_tasks'],
            'nodes': [
                {
                    'id': node.id,
                    'capacity': node.capacity,
                    'current_load': node.get_current_load(),
                    'tasks_count': len(node.tasks),
                    'tasks': [
                        {
                            'id': task.id,
                            'type': task.task_type,
                            'remaining': task.remaining_work,
                            'total': task.total_work
                        }
                        for task in node.tasks
                    ]
                }
                for node in self.nodes
            ]
        }
