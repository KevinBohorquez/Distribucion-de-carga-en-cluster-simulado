"""
Análisis de Resultados Experimentales
Genera tablas, gráficos y estadísticas a partir de los datos recolectados
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List
import matplotlib.pyplot as plt
import seaborn as sns


class ResultsAnalyzer:
    """Analiza resultados y genera reportes"""
    
    def __init__(self, results_file: str):
        """
        Args:
            results_file: Ruta al archivo JSON con todos los resultados
        """
        with open(results_file, 'r') as f:
            self.results = json.load(f)
        
        # Filtrar solo exitosos
        self.successful_results = [
            r for r in self.results if r['status'] == 'success'
        ]
        
        print(f"✅ Cargados {len(self.successful_results)} resultados exitosos")
        print(f"⚠️  Fallidos: {len(self.results) - len(self.successful_results)}")
    
    def generate_summary_tables(self) -> Dict[str, pd.DataFrame]:
        """Genera tablas resumen estilo paper"""
        
        algorithms = sorted(set(r['algorithm'] for r in self.successful_results))
        scenarios = sorted(set(r['scenario'] for r in self.successful_results))
        
        # Tabla 1: Makespan
        makespan_data = []
        for scenario in scenarios:
            row = {'Escenario': scenario}
            for algo in algorithms:
                values = [
                    r['metrics']['makespan'] 
                    for r in self.successful_results 
                    if r['algorithm'] == algo and r['scenario'] == scenario
                ]
                if values:
                    median = np.median(values)
                    ci_lower = np.percentile(values, 2.5)
                    ci_upper = np.percentile(values, 97.5)
                    row[algo] = f"{median:.3f} [{ci_lower:.3f}, {ci_upper:.3f}]"
                else:
                    row[algo] = "N/A"
            makespan_data.append(row)
        
        df_makespan = pd.DataFrame(makespan_data)
        
        # Tabla 2: Utilización CPU
        cpu_data = []
        for scenario in scenarios:
            row = {'Escenario': scenario}
            for algo in algorithms:
                values = [
                    r['metrics']['avg_cpu_utilization'] 
                    for r in self.successful_results 
                    if r['algorithm'] == algo and r['scenario'] == scenario
                ]
                if values:
                    median = np.median(values)
                    ci_lower = np.percentile(values, 2.5)
                    ci_upper = np.percentile(values, 97.5)
                    row[algo] = f"{median:.2f} [{ci_lower:.2f}, {ci_upper:.2f}]"
                else:
                    row[algo] = "N/A"
            cpu_data.append(row)
        
        df_cpu = pd.DataFrame(cpu_data)
        
        # Tabla 3: Varianza de Carga
        variance_data = []
        for scenario in scenarios:
            row = {'Escenario': scenario}
            for algo in algorithms:
                values = [
                    r['metrics']['load_variance'] 
                    for r in self.successful_results 
                    if r['algorithm'] == algo and r['scenario'] == scenario
                ]
                if values:
                    median = np.median(values)
                    ci_lower = np.percentile(values, 2.5)
                    ci_upper = np.percentile(values, 97.5)
                    row[algo] = f"{median:.3f} [{ci_lower:.3f}, {ci_upper:.3f}]"
                else:
                    row[algo] = "N/A"
            variance_data.append(row)
        
        df_variance = pd.DataFrame(variance_data)
        
        # Tabla 4: Latencia
        latency_data = []
        for scenario in scenarios:
            row = {'Escenario': scenario}
            for algo in algorithms:
                values = [
                    r['metrics']['avg_latency'] 
                    for r in self.successful_results 
                    if r['algorithm'] == algo and r['scenario'] == scenario
                ]
                if values:
                    median = np.median(values)
                    ci_lower = np.percentile(values, 2.5)
                    ci_upper = np.percentile(values, 97.5)
                    row[algo] = f"{median:.3f} [{ci_lower:.3f}, {ci_upper:.3f}]"
                else:
                    row[algo] = "N/A"
            latency_data.append(row)
        
        df_latency = pd.DataFrame(latency_data)
        
        return {
            'makespan': df_makespan,
            'cpu_utilization': df_cpu,
            'load_variance': df_variance,
            'avg_latency': df_latency
        }
    
    def print_latex_tables(self, tables: Dict[str, pd.DataFrame], output_dir: str = "latex_tables"):
        """Genera tablas en formato LaTeX"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        titles = {
            'makespan': 'Makespan (segundos) por algoritmo y escenario',
            'cpu_utilization': 'Utilización CPU Media (%) por algoritmo y escenario',
            'load_variance': 'Varianza de Carga por algoritmo y escenario',
            'avg_latency': 'Latencia Promedio (segundos) por algoritmo y escenario'
        }
        
        for metric, df in tables.items():
            latex = df.to_latex(index=False, escape=False)
            
            # Guardar
            filename = output_path / f"table_{metric}.tex"
            with open(filename, 'w') as f:
                f.write(f"% {titles[metric]}\n")
                f.write(latex)
            
            print(f"📄 Tabla LaTeX guardada: {filename}")
    
    def generate_plots(self, output_dir: str = "plots"):
        """Genera gráficos de resultados"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Configurar estilo
        sns.set_style("whitegrid")
        sns.set_palette("husl")
        
        algorithms = sorted(set(r['algorithm'] for r in self.successful_results))
        scenarios = sorted(set(r['scenario'] for r in self.successful_results))
        
        # Gráfico 1: Makespan por algoritmo y escenario
        fig, ax = plt.subplots(figsize=(12, 6))
        
        data_for_plot = []
        for r in self.successful_results:
            data_for_plot.append({
                'Algoritmo': r['algorithm'],
                'Escenario': r['scenario'],
                'Makespan': r['metrics']['makespan']
            })
        
        df_plot = pd.DataFrame(data_for_plot)
        
        # Box plot
        df_plot_pivot = df_plot.pivot_table(
            values='Makespan', 
            index='Escenario', 
            columns='Algoritmo',
            aggfunc=list
        )
        
        positions = np.arange(len(scenarios))
        width = 0.2
        
        for i, algo in enumerate(algorithms):
            values = [df_plot_pivot.loc[sc, algo] if sc in df_plot_pivot.index else [] 
                     for sc in scenarios]
            offset = (i - len(algorithms)/2 + 0.5) * width
            bp = ax.boxplot(values, positions=positions + offset, widths=width,
                           patch_artist=True, showmeans=True)
            for patch in bp['boxes']:
                patch.set_facecolor(plt.cm.Set3(i))
        
        ax.set_xticks(positions)
        ax.set_xticklabels(scenarios, rotation=15, ha='right')
        ax.set_ylabel('Makespan (segundos)')
        ax.set_title('Distribución de Makespan por Algoritmo y Escenario')
        ax.legend(algorithms, loc='upper left')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path / 'makespan_boxplot.png', dpi=300)
        plt.close()
        
        print(f"📊 Gráfico guardado: {output_path / 'makespan_boxplot.png'}")
        
        # Gráfico 2: Varianza por algoritmo
        fig, ax = plt.subplots(figsize=(12, 6))
        
        variance_data = []
        for r in self.successful_results:
            variance_data.append({
                'Algoritmo': r['algorithm'],
                'Escenario': r['scenario'],
                'Varianza': r['metrics']['load_variance']
            })
        
        df_var = pd.DataFrame(variance_data)
        
        # Grouped bar chart con medianas
        medians = df_var.groupby(['Escenario', 'Algoritmo'])['Varianza'].median().unstack()
        
        medians.plot(kind='bar', ax=ax, width=0.8, edgecolor='black', linewidth=0.5)
        ax.set_ylabel('Varianza de Carga')
        ax.set_title('Varianza de Carga por Algoritmo y Escenario (Mediana)')
        ax.set_xlabel('Escenario')
        ax.legend(title='Algoritmo', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(True, alpha=0.3, axis='y')
        plt.xticks(rotation=15, ha='right')
        
        plt.tight_layout()
        plt.savefig(output_path / 'variance_comparison.png', dpi=300)
        plt.close()
        
        print(f"📊 Gráfico guardado: {output_path / 'variance_comparison.png'}")
    
    def generate_statistical_report(self, output_file: str = "statistical_report.txt"):
        """Genera un reporte estadístico detallado"""
        
        with open(output_file, 'w') as f:
            f.write("="*70 + "\n")
            f.write("REPORTE ESTADÍSTICO DETALLADO\n")
            f.write("="*70 + "\n\n")
            
            algorithms = sorted(set(r['algorithm'] for r in self.successful_results))
            scenarios = sorted(set(r['scenario'] for r in self.successful_results))
            
            for scenario in scenarios:
                f.write(f"\n{'='*70}\n")
                f.write(f"ESCENARIO: {scenario}\n")
                f.write(f"{'='*70}\n\n")
                
                for algo in algorithms:
                    values = [
                        r['metrics'] 
                        for r in self.successful_results 
                        if r['algorithm'] == algo and r['scenario'] == scenario
                    ]
                    
                    if not values:
                        continue
                    
                    f.write(f"\n{algo.upper()}:\n")
                    f.write("-" * 50 + "\n")
                    
                    # Makespan
                    makespans = [v['makespan'] for v in values]
                    f.write(f"Makespan:\n")
                    f.write(f"  n = {len(makespans)}\n")
                    f.write(f"  Mediana = {np.median(makespans):.6f} s\n")
                    f.write(f"  Media = {np.mean(makespans):.6f} s\n")
                    f.write(f"  Desv. Est. = {np.std(makespans):.6f} s\n")
                    f.write(f"  IC 95% = [{np.percentile(makespans, 2.5):.6f}, {np.percentile(makespans, 97.5):.6f}]\n")
                    f.write(f"  Min = {np.min(makespans):.6f} s\n")
                    f.write(f"  Max = {np.max(makespans):.6f} s\n\n")
                    
                    # CPU
                    cpus = [v['avg_cpu_utilization'] for v in values]
                    f.write(f"Utilización CPU:\n")
                    f.write(f"  Mediana = {np.median(cpus):.6f} %\n")
                    f.write(f"  Media = {np.mean(cpus):.6f} %\n")
                    f.write(f"  Desv. Est. = {np.std(cpus):.6f} %\n\n")
                    
                    # Varianza
                    variances = [v['load_variance'] for v in values]
                    f.write(f"Varianza de Carga:\n")
                    f.write(f"  Mediana = {np.median(variances):.6f}\n")
                    f.write(f"  Media = {np.mean(variances):.6f}\n")
                    f.write(f"  Desv. Est. = {np.std(variances):.6f}\n\n")
                    
                    # Latencia
                    latencies = [v['avg_latency'] for v in values]
                    f.write(f"Latencia Promedio:\n")
                    f.write(f"  Mediana = {np.median(latencies):.6f} s\n")
                    f.write(f"  Media = {np.mean(latencies):.6f} s\n")
                    f.write(f"  Desv. Est. = {np.std(latencies):.6f} s\n")
        
        print(f"📝 Reporte estadístico guardado: {output_file}")
    
    def generate_markdown_tables(self, tables: Dict[str, pd.DataFrame], 
                                 output_file: str = "results_tables.md"):
        """Genera tablas en formato Markdown para README"""
        
        with open(output_file, 'w') as f:
            f.write("# Resultados Experimentales\n\n")
            f.write(f"**Total de ejecuciones:** {len(self.successful_results)}\n\n")
            f.write("Nota: Valores reportados como mediana [IC 95%]\n\n")
            
            titles = {
                'makespan': '## Makespan (segundos)',
                'cpu_utilization': '## Utilización CPU Media (%)',
                'load_variance': '## Varianza de Carga',
                'avg_latency': '## Latencia Promedio (segundos)'
            }
            
            for metric, df in tables.items():
                f.write(f"\n{titles[metric]}\n\n")
                f.write(df.to_markdown(index=False))
                f.write("\n\n")
        
        print(f"📄 Tablas Markdown guardadas: {output_file}")


def main():
    """Función principal de análisis"""
    
    # Buscar el archivo de resultados más reciente
    results_dir = Path("resultados_experimentos")
    result_files = list(results_dir.glob("all_results_*.json"))
    
    if not result_files:
        print("❌ No se encontraron archivos de resultados")
        print("   Ejecuta primero: python batch_experiments.py")
        return
    
    # Usar el más reciente
    latest_file = max(result_files, key=lambda p: p.stat().st_mtime)
    print(f"📂 Analizando: {latest_file}\n")
    
    # Crear analizador
    analyzer = ResultsAnalyzer(str(latest_file))
    
    # Generar tablas
    print("\n📊 Generando tablas resumen...")
    tables = analyzer.generate_summary_tables()
    
    # Imprimir en consola
    print("\n" + "="*70)
    print("TABLA: MAKESPAN (segundos)")
    print("="*70)
    print(tables['makespan'].to_string(index=False))
    
    print("\n" + "="*70)
    print("TABLA: VARIANZA DE CARGA")
    print("="*70)
    print(tables['load_variance'].to_string(index=False))
    
    # Exportar
    print("\n📤 Exportando resultados...")
    analyzer.print_latex_tables(tables)
    analyzer.generate_markdown_tables(tables)
    analyzer.generate_statistical_report()
    
    # Generar gráficos
    print("\n📊 Generando gráficos...")
    analyzer.generate_plots()
    
    print("\n✅ Análisis completado!")
    print("\nArchivos generados:")
    print("  📁 latex_tables/ - Tablas en formato LaTeX")
    print("  📁 plots/ - Gráficos PNG")
    print("  📄 results_tables.md - Tablas en Markdown")
    print("  📄 statistical_report.txt - Reporte detallado")


if __name__ == "__main__":
    # Instalar dependencias si es necesario
    try:
        import matplotlib
        import seaborn
    except ImportError:
        print("⚠️  Instalando dependencias...")
        import subprocess
        subprocess.run(["pip", "install", "matplotlib", "seaborn", "tabulate", "--break-system-packages"])
    
    main()
