"""
Sistema de Ejecución Automática de Experimentos
Para el Simulador de Balanceo de Carga en Clúster

Ejecuta múltiples corridas por cada combinación de algoritmo × escenario
y recolecta métricas en formato JSON para análisis posterior.
"""

import json
import time
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import numpy as np

# Ajusta estos imports según tu estructura
# from src.simulation.engine import SimulationEngine
# from src.simulation.node import Node
# from src.simulation.task import Task
# from src.simulation.scenario_loader import ScenarioLoader
# from src.algorithms.load_balancing import get_algorithm


class ExperimentRunner:
    """Ejecuta y recolecta resultados de múltiples experimentos"""
    
    def __init__(self, output_dir: str = "resultados_experimentos"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Configuración de experimentos
        self.algorithms = ["round-robin", "least-loaded", "random", "weighted"]
        self.scenarios = ["Escenario1", "Escenario2", "Escenario3", "Escenario4"]
        self.num_runs = 30  # Corridas por combinación
        
        # Resultados
        self.results = []
        
    def generate_seeds(self, n: int) -> List[int]:
        """Genera n seeds aleatorias únicas"""
        # Usar random.org o un generador de calidad
        random.seed(int(time.time()))
        seeds = random.sample(range(1, 10_000_000), n)
        return seeds
    
    def run_single_experiment(self, algorithm: str, scenario: str, seed: int, 
                            scenario_loader, run_id: int) -> Dict:
        """
        Ejecuta una simulación individual y retorna métricas
        
        Args:
            algorithm: Nombre del algoritmo
            scenario: Nombre del escenario
            seed: Seed para reproducibilidad
            scenario_loader: Instancia del cargador de escenarios
            run_id: ID único de la corrida
        
        Returns:
            Diccionario con métricas de la ejecución
        """
        print(f"  [Run {run_id:2d}/30] Ejecutando {algorithm:15s} | {scenario} | Seed: {seed}")
        
        try:
            # Configurar seed
            random.seed(seed)
            np.random.seed(seed)
            
            # Cargar escenario
            nodes, tasks = scenario_loader.load_scenario(scenario)
            
            # Obtener algoritmo
            from src.algorithms.load_balancing import get_algorithm
            algo_instance = get_algorithm(algorithm)
            
            # Crear y ejecutar simulación
            from src.simulation.engine import SimulationEngine
            from src.simulation.task import Task
            Task.reset_counter()  # Reiniciar IDs
            
            engine = SimulationEngine(nodes, algo_instance)
            engine.load_tasks(tasks)
            
            # Medir tiempo de ejecución
            start_time = time.time()
            engine.start()
            
            # Ejecutar hasta completar
            while engine.step():
                pass
            
            execution_time = time.time() - start_time
            
            # Recolectar métricas
            metrics = engine.get_metrics()
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'run_id': run_id,
                'algorithm': algorithm,
                'scenario': scenario,
                'seed': seed,
                'execution_time_seconds': execution_time,
                'metrics': {
                    'makespan': metrics['makespan'],
                    'completed_tasks': metrics['completed_count'],
                    'total_tasks': metrics['total_tasks'],
                    'avg_cpu_utilization': metrics['avg_cpu_utilization'],
                    'load_variance': metrics['load_variance'],
                    'avg_latency': metrics['avg_latency']
                },
                'status': 'success'
            }
            
            return result
            
        except Exception as e:
            print(f"    ⚠️ Error en ejecución: {str(e)}")
            return {
                'timestamp': datetime.now().isoformat(),
                'run_id': run_id,
                'algorithm': algorithm,
                'scenario': scenario,
                'seed': seed,
                'status': 'error',
                'error_message': str(e)
            }
    
    def run_all_experiments(self, scenario_loader_path: str):
        """
        Ejecuta todos los experimentos configurados
        
        Args:
            scenario_loader_path: Ruta al archivo Excel con escenarios
        """
        from src.simulation.scenario_loader import ScenarioLoader
        
        # Cargar escenarios una vez
        scenario_loader = ScenarioLoader(scenario_loader_path)
        
        total_experiments = len(self.algorithms) * len(self.scenarios) * self.num_runs
        current_experiment = 0
        
        print("="*70)
        print(f"INICIANDO BATERÍA DE EXPERIMENTOS")
        print("="*70)
        print(f"Algoritmos: {len(self.algorithms)} ({', '.join(self.algorithms)})")
        print(f"Escenarios: {len(self.scenarios)} ({', '.join(self.scenarios)})")
        print(f"Corridas por combinación: {self.num_runs}")
        print(f"Total de ejecuciones: {total_experiments}")
        print("="*70)
        
        start_time_total = time.time()
        
        # Loop principal
        for algorithm in self.algorithms:
            for scenario in self.scenarios:
                print(f"\n{'='*70}")
                print(f"Combinación: {algorithm.upper()} × {scenario}")
                print(f"{'='*70}")
                
                # Generar seeds para esta combinación
                seeds = self.generate_seeds(self.num_runs)
                
                # Ejecutar las 30 corridas
                for run_id in range(1, self.num_runs + 1):
                    seed = seeds[run_id - 1]
                    
                    result = self.run_single_experiment(
                        algorithm=algorithm,
                        scenario=scenario,
                        seed=seed,
                        scenario_loader=scenario_loader,
                        run_id=run_id
                    )
                    
                    self.results.append(result)
                    current_experiment += 1
                    
                    # Progreso general
                    progress = (current_experiment / total_experiments) * 100
                    print(f"    Progreso total: {current_experiment}/{total_experiments} ({progress:.1f}%)")
                
                # Guardar resultados parciales después de cada combinación
                self._save_partial_results(algorithm, scenario)
        
        total_time = time.time() - start_time_total
        
        print("\n" + "="*70)
        print("✅ EXPERIMENTOS COMPLETADOS")
        print("="*70)
        print(f"Total de ejecuciones: {current_experiment}")
        print(f"Tiempo total: {total_time/60:.2f} minutos")
        print(f"Tiempo promedio por ejecución: {total_time/current_experiment:.2f} segundos")
        print("="*70)
        
        # Guardar resultados finales
        self._save_final_results()
        
        return self.results
    
    def _save_partial_results(self, algorithm: str, scenario: str):
        """Guarda resultados parciales por combinación"""
        filename = f"results_{algorithm}_{scenario}.json"
        filepath = self.output_dir / filename
        
        # Filtrar resultados de esta combinación
        combo_results = [
            r for r in self.results 
            if r['algorithm'] == algorithm and r['scenario'] == scenario
        ]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(combo_results, f, indent=2, ensure_ascii=False)
        
        print(f"    💾 Guardado parcial: {filename}")
    
    def _save_final_results(self):
        """Guarda todos los resultados en un archivo consolidado"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"all_results_{timestamp}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Resultados completos guardados: {filename}")
        
        # También guardar resumen
        summary_file = self.output_dir / f"summary_{timestamp}.json"
        summary = self._generate_summary()
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"📊 Resumen guardado: summary_{timestamp}.json")
    
    def _generate_summary(self) -> Dict:
        """Genera un resumen estadístico de todos los experimentos"""
        summary = {
            'total_experiments': len(self.results),
            'successful': sum(1 for r in self.results if r['status'] == 'success'),
            'failed': sum(1 for r in self.results if r['status'] == 'error'),
            'by_combination': {}
        }
        
        # Agrupar por combinación
        for algorithm in self.algorithms:
            for scenario in self.scenarios:
                key = f"{algorithm}_{scenario}"
                combo_results = [
                    r for r in self.results 
                    if r['algorithm'] == algorithm 
                    and r['scenario'] == scenario 
                    and r['status'] == 'success'
                ]
                
                if combo_results:
                    # Extraer métricas
                    makespans = [r['metrics']['makespan'] for r in combo_results]
                    cpus = [r['metrics']['avg_cpu_utilization'] for r in combo_results]
                    variances = [r['metrics']['load_variance'] for r in combo_results]
                    latencies = [r['metrics']['avg_latency'] for r in combo_results]
                    
                    summary['by_combination'][key] = {
                        'n': len(combo_results),
                        'makespan': {
                            'median': float(np.median(makespans)),
                            'mean': float(np.mean(makespans)),
                            'std': float(np.std(makespans)),
                            'min': float(np.min(makespans)),
                            'max': float(np.max(makespans)),
                            'ci_95_lower': float(np.percentile(makespans, 2.5)),
                            'ci_95_upper': float(np.percentile(makespans, 97.5))
                        },
                        'cpu_utilization': {
                            'median': float(np.median(cpus)),
                            'mean': float(np.mean(cpus)),
                            'std': float(np.std(cpus))
                        },
                        'variance': {
                            'median': float(np.median(variances)),
                            'mean': float(np.mean(variances)),
                            'std': float(np.std(variances))
                        },
                        'latency': {
                            'median': float(np.median(latencies)),
                            'mean': float(np.mean(latencies)),
                            'std': float(np.std(latencies))
                        }
                    }
        
        return summary


def main():
    """Función principal para ejecutar los experimentos"""
    
    # Ruta al archivo de escenarios
    SCENARIO_FILE = "data/escenarios_simulados_actualizado.xlsx"
    
    # Crear runner
    runner = ExperimentRunner(output_dir="resultados_experimentos")
    
    # Ejecutar todos los experimentos
    print("\n🚀 Iniciando ejecución automática de experimentos...\n")
    
    results = runner.run_all_experiments(SCENARIO_FILE)
    
    print("\n✅ Proceso completado!")
    print(f"📁 Los resultados están en: {runner.output_dir}/")
    print("\nArchivos generados:")
    print("  - all_results_*.json (todos los datos)")
    print("  - summary_*.json (resumen con medianas, IC 95%, etc.)")
    print("  - results_*_*.json (resultados por combinación)")


if __name__ == "__main__":
    main()
