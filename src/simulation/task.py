"""
Clase Task - Representa una tarea a procesar
"""

class Task:
    _id_counter = 0
    
    def __init__(self, required_mips: float, task_type: str = "normal", arrival_time: float = 0):
        """
        Inicializa una tarea
        
        Args:
            required_mips: Trabajo total requerido en MIPS
            task_type: Tipo de tarea (small, normal, large)
            arrival_time: Tiempo de llegada al sistema
        """
        Task._id_counter += 1
        self.id = Task._id_counter
        self.total_work = required_mips
        self.remaining_work = required_mips
        self.task_type = task_type
        self.arrival_time = arrival_time
        self.assigned_time = -1
        self.completion_time = -1
        self.assigned_node_id = -1
    
    def is_completed(self) -> bool:
        """Verifica si la tarea está completada"""
        return self.remaining_work <= 0
    
    def get_wait_time(self) -> float:
        """Retorna el tiempo de espera (arrival -> assigned)"""
        if self.assigned_time < 0:
            return 0
        return self.assigned_time - self.arrival_time
    
    def get_execution_time(self) -> float:
        """Retorna el tiempo de ejecución (assigned -> completed)"""
        if self.completion_time < 0:
            return 0
        return self.completion_time - self.assigned_time
    
    def get_total_latency(self) -> float:
        """Retorna la latencia total (arrival -> completed)"""
        if self.completion_time < 0:
            return 0
        return self.completion_time - self.arrival_time
    
    def get_progress_percentage(self) -> float:
        """Retorna el porcentaje de progreso"""
        if self.total_work == 0:
            return 100.0
        return ((self.total_work - self.remaining_work) / self.total_work) * 100
    
    @classmethod
    def reset_counter(cls):
        """Reinicia el contador de IDs"""
        cls._id_counter = 0
    
    def __repr__(self):
        return f"Task(id={self.id}, type={self.task_type}, work={self.remaining_work:.0f}/{self.total_work:.0f})"
