"""
Cargador de escenarios desde archivo Excel
"""
import pandas as pd
from typing import List, Dict, Tuple
from src.simulation.node import Node
from src.simulation.task import Task


class ScenarioLoader:
    """Carga escenarios desde archivo Excel"""
    
    def __init__(self, excel_path: str):
        """
        Inicializa el cargador de escenarios
        
        Args:
            excel_path: Ruta al archivo Excel con los escenarios
        """
        self.excel_path = excel_path
        self.scenarios_data = {}
        self.config_data = None
        self._load_data()
    
    def _load_data(self):
        """Carga todos los datos del Excel"""
        try:
            xls = pd.ExcelFile(self.excel_path)
            
            # Cargar configuración de nodos
            self.config_data = pd.read_excel(xls, sheet_name='Config')
            
            # Cargar datos de cada escenario
            for sheet in xls.sheet_names:
                if sheet.startswith('Escenario'):
                    self.scenarios_data[sheet] = pd.read_excel(xls, sheet_name=sheet)
        
        except Exception as e:
            raise Exception(f"Error al cargar datos de escenarios: {e}")
    
    def get_available_scenarios(self) -> List[str]:
        """Retorna la lista de escenarios disponibles"""
        return sorted(self.scenarios_data.keys())
    
    def load_scenario(self, scenario_name: str) -> Tuple[List[Node], List[Task]]:
        """
        Carga un escenario completo (nodos y tareas)
        
        Args:
            scenario_name: Nombre del escenario (ej: "Escenario1")
            
        Returns:
            Tupla con (lista de nodos, lista de tareas)
        """
        if scenario_name not in self.scenarios_data:
            raise ValueError(f"Escenario '{scenario_name}' no encontrado")
        
        # Cargar nodos
        nodes = self._load_nodes(scenario_name)
        
        # Cargar tareas
        tasks = self._load_tasks(scenario_name)
        
        return nodes, tasks
    
    def _load_nodes(self, scenario_name: str) -> List[Node]:
        """Carga los nodos de un escenario"""
        scenario_config = self.config_data[self.config_data['scenario'] == scenario_name]
        
        if scenario_config.empty:
            raise ValueError(f"No se encontró configuración para '{scenario_name}'")
        
        nodes = []
        for _, row in scenario_config.iterrows():
            node_id = int(row['node_id']) - 1  # Ajustar a índice base 0
            capacity = float(row['node_mips_capacity'])
            nodes.append(Node(node_id, capacity))
        
        return nodes
    
    def _load_tasks(self, scenario_name: str) -> List[Task]:
        """Carga las tareas de un escenario"""
        tasks_data = self.scenarios_data[scenario_name]
        
        tasks = []
        for _, row in tasks_data.iterrows():
            arrival_time = float(row['arrival_time'])
            required_mips = float(row['required_mips'])
            task_type = str(row['task_type'])
            
            task = Task(required_mips, task_type, arrival_time)
            tasks.append(task)
        
        return tasks
    
    def get_scenario_info(self, scenario_name: str) -> Dict:
        """
        Obtiene información sobre un escenario
        
        Args:
            scenario_name: Nombre del escenario
            
        Returns:
            Diccionario con información del escenario
        """
        if scenario_name not in self.scenarios_data:
            return {}
        
        tasks_data = self.scenarios_data[scenario_name]
        scenario_config = self.config_data[self.config_data['scenario'] == scenario_name]
        
        return {
            'name': scenario_name,
            'num_nodes': len(scenario_config),
            'num_tasks': len(tasks_data),
            'node_capacities': scenario_config['node_mips_capacity'].tolist(),
            'task_types': tasks_data['task_type'].value_counts().to_dict(),
            'avg_task_size': tasks_data['required_mips'].mean(),
            'total_work': tasks_data['required_mips'].sum(),
            'arrival_time_range': (tasks_data['arrival_time'].min(), tasks_data['arrival_time'].max())
        }


# Descripciones de los escenarios
SCENARIO_DESCRIPTIONS = {
    'Escenario1': 'Homogéneo (4×1.0) y Uniforme',
    'Escenario2': 'Heterogéneo y Uniforme',
    'Escenario3': 'Homogéneo con Picos de Carga',
    'Escenario4': 'Homogéneo con Tareas Variables'
}


def get_scenario_description(scenario_name: str) -> str:
    """Obtiene la descripción de un escenario"""
    return SCENARIO_DESCRIPTIONS.get(scenario_name, scenario_name)
