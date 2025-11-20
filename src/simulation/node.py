"""
Clase Node - Representa un nodo en el clúster
"""

class Node:
    def __init__(self, node_id: int, capacity: float):
        """
        Inicializa un nodo del clúster
        
        Args:
            node_id: Identificador único del nodo
            capacity: Capacidad de procesamiento en MIPS
        """
        self.id = node_id
        self.capacity = capacity
        self.tasks = []  # Cola de tareas asignadas
        self.total_processed = 0  # Total de trabajo procesado
        self.active_time = 0  # Tiempo que ha estado activo
    
    def get_current_load(self) -> float:
        """Retorna la carga actual (trabajo pendiente) del nodo"""
        return sum(task.remaining_work for task in self.tasks)
    
    def get_normalized_load(self) -> float:
        """Retorna la carga normalizada por capacidad"""
        return self.get_current_load() / self.capacity if self.capacity > 0 else 0
    
    def is_idle(self) -> bool:
        """Verifica si el nodo está inactivo"""
        return len(self.tasks) == 0
    
    def process_tasks(self, time_delta: float) -> list:
        """
        Procesa tareas durante un intervalo de tiempo
        
        Args:
            time_delta: Tiempo transcurrido en milisegundos
            
        Returns:
            Lista de tareas completadas en este intervalo
        """
        completed = []
        
        if len(self.tasks) == 0:
            return completed
        
        # Procesar la primera tarea (la activa)
        work_done = self.capacity * (time_delta / 1000.0)  # Convertir ms a segundos
        self.total_processed += work_done
        self.active_time += time_delta
        
        # Aplicar trabajo a la tarea actual
        if self.tasks:
            self.tasks[0].remaining_work -= work_done
            
            # Si se completó, moverla a la lista de completadas
            if self.tasks[0].remaining_work <= 0:
                task = self.tasks.pop(0)
                
                # Si hay exceso de trabajo, aplicarlo a la siguiente tarea
                if task.remaining_work < 0 and self.tasks:
                    self.tasks[0].remaining_work += task.remaining_work
                
                task.remaining_work = 0
                completed.append(task)
        
        return completed
    
    def add_task(self, task):
        """Añade una tarea a la cola del nodo"""
        self.tasks.append(task)
    
    def __repr__(self):
        return f"Node(id={self.id}, capacity={self.capacity}, tasks={len(self.tasks)})"
