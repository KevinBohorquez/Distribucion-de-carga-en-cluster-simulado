"""
Algoritmos de balanceo de carga
"""
import random
from typing import List
from src.simulation.node import Node
from src.simulation.task import Task


class LoadBalancingAlgorithm:
    """Clase base para algoritmos de balanceo"""
    
    def __init__(self, name: str):
        self.name = name
        self.state = {}  # Estado interno del algoritmo
    
    def select_node(self, nodes: List[Node], task: Task) -> Node:
        """
        Selecciona un nodo para asignar una tarea
        
        Args:
            nodes: Lista de nodos disponibles
            task: Tarea a asignar
            
        Returns:
            Nodo seleccionado
        """
        raise NotImplementedError("Debe implementarse en subclases")
    
    def reset(self):
        """Reinicia el estado del algoritmo"""
        self.state = {}


class RoundRobinAlgorithm(LoadBalancingAlgorithm):
    """Algoritmo Round-Robin: asigna tareas de forma cíclica"""
    
    def __init__(self):
        super().__init__("Round-Robin")
        self.state['current_index'] = 0
    
    def select_node(self, nodes: List[Node], task: Task) -> Node:
        if not nodes:
            raise ValueError("No hay nodos disponibles")
        
        node = nodes[self.state['current_index']]
        self.state['current_index'] = (self.state['current_index'] + 1) % len(nodes)
        return node
    
    def reset(self):
        super().reset()
        self.state['current_index'] = 0


class LeastLoadedAlgorithm(LoadBalancingAlgorithm):
    """Algoritmo Least-Loaded: asigna al nodo con menor carga"""
    
    def __init__(self):
        super().__init__("Least-Loaded")
    
    def select_node(self, nodes: List[Node], task: Task) -> Node:
        if not nodes:
            raise ValueError("No hay nodos disponibles")
        
        # Encontrar nodo con menor carga absoluta
        min_load = float('inf')
        selected_node = nodes[0]
        
        for node in nodes:
            current_load = node.get_current_load()
            if current_load < min_load:
                min_load = current_load
                selected_node = node
        
        return selected_node


class RandomAlgorithm(LoadBalancingAlgorithm):
    """Algoritmo Random: asignación aleatoria"""
    
    def __init__(self):
        super().__init__("Random")
    
    def select_node(self, nodes: List[Node], task: Task) -> Node:
        if not nodes:
            raise ValueError("No hay nodos disponibles")
        
        return random.choice(nodes)


class WeightedAlgorithm(LoadBalancingAlgorithm):
    """Algoritmo Weighted: considera la capacidad del nodo"""
    
    def __init__(self):
        super().__init__("Weighted (Least-Loaded)")
    
    def select_node(self, nodes: List[Node], task: Task) -> Node:
        if not nodes:
            raise ValueError("No hay nodos disponibles")
        
        # Encontrar nodo con menor carga normalizada (carga/capacidad)
        min_normalized_load = float('inf')
        selected_node = nodes[0]
        
        for node in nodes:
            normalized_load = node.get_normalized_load()
            if normalized_load < min_normalized_load:
                min_normalized_load = normalized_load
                selected_node = node
        
        return selected_node


# Diccionario de algoritmos disponibles
ALGORITHMS = {
    'round-robin': RoundRobinAlgorithm,
    'least-loaded': LeastLoadedAlgorithm,
    'random': RandomAlgorithm,
    'weighted': WeightedAlgorithm
}


def get_algorithm(algorithm_name: str) -> LoadBalancingAlgorithm:
    """
    Obtiene una instancia del algoritmo por nombre
    
    Args:
        algorithm_name: Nombre del algoritmo
        
    Returns:
        Instancia del algoritmo
    """
    algorithm_class = ALGORITHMS.get(algorithm_name.lower())
    if algorithm_class is None:
        raise ValueError(f"Algoritmo desconocido: {algorithm_name}")
    return algorithm_class()
