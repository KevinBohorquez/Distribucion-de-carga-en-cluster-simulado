#!/usr/bin/env python3
"""
Script de prueba del simulador (sin GUI)
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.simulation.scenario_loader import ScenarioLoader, get_scenario_description
from src.algorithms.load_balancing import get_algorithm, ALGORITHMS
from src.simulation.engine import SimulationEngine


def test_scenario(scenario_name: str, algorithm_name: str, max_steps: int = 10000):
    """
    Prueba un escenario con un algoritmo específico
    
    Args:
        scenario_name: Nombre del escenario
        algorithm_name: Nombre del algoritmo
        max_steps: Máximo número de pasos de simulación
    """
    print(f"\n{'='*70}")
    print(f"Probando: {scenario_name} con {algorithm_name}")
    print(f"{'='*70}\n")
    
    # Cargar escenario
    loader = ScenarioLoader('data/escenarios_simulados_actualizado.xlsx')
    nodes, tasks = loader.load_scenario(scenario_name)
    
    print(f"📊 Configuración:")
    print(f"   Nodos: {len(nodes)}")
    print(f"   Capacidades: {[f'{n.capacity:.0f}' for n in nodes]}")
    print(f"   Tareas totales: {len(tasks)}")
    print(f"   Algoritmo: {algorithm_name}\n")
    
    # Crear motor
    algorithm = get_algorithm(algorithm_name)
    engine = SimulationEngine(nodes, algorithm)
    engine.load_tasks(tasks)
    engine.start()
    
    # Simular
    step = 0
    print("⏳ Ejecutando simulación...\n")
    
    while engine.is_running and step < max_steps:
        engine.step()
        step += 1
        
        # Mostrar progreso cada 1000 pasos
        if step % 1000 == 0:
            metrics = engine.get_metrics()
            print(f"   Paso {step}: {metrics['completed_count']}/{metrics['total_tasks']} tareas completadas")
    
    # Resultados finales
    metrics = engine.get_metrics()
    
    print(f"\n{'='*70}")
    print("📈 RESULTADOS FINALES")
    print(f"{'='*70}\n")
    print(f"⏱️  Makespan (Tiempo Total):      {metrics['makespan']:.6f} segundos")
    print(f"✅ Tareas Completadas:            {metrics['completed_count']}/{metrics['total_tasks']}")
    print(f"💻 Utilización CPU Media:         {metrics['avg_cpu_utilization']:.6f} %")
    print(f"📊 Varianza de Carga:             {metrics['load_variance']:.6f}")
    print(f"⚡ Latencia Media:                {metrics['avg_latency']:.6f} segundos")
    print(f"\n   Total de pasos ejecutados: {step}")
    print(f"{'='*70}\n")


def main():
    """Función principal de prueba"""
    print("\n" + "="*70)
    print("🚀 SIMULADOR DE BALANCEO DE CARGA - PRUEBA SIN GUI")
    print("="*70)
    
    # Probar un escenario rápido
    test_scenario('Escenario1', 'round-robin', max_steps=20000)
    
    print("\n✅ Prueba completada exitosamente!")
    print("\n💡 Para ejecutar la interfaz gráfica, usa: python main.py\n")


if __name__ == "__main__":
    main()
