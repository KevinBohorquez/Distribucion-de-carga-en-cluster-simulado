# Simulador de Distribución de Carga en Clúster

Simulador visual de balanceo de carga en clústers distribuidos con múltiples algoritmos y escenarios predefinidos.

## 🚀 Características

- **4 Algoritmos de Balanceo:**
  - Round-Robin: Asignación cíclica
  - Least-Loaded: Asigna al nodo con menor carga
  - Random: Asignación aleatoria
  - Weighted: Considera capacidad del nodo

- **4 Escenarios Predefinidos:**
  - Escenario 1: Clúster homogéneo (4×1.0) con tareas uniformes
  - Escenario 2: Clúster heterogéneo con tareas uniformes
  - Escenario 3: Clúster homogéneo con picos de carga
  - Escenario 4: Clúster homogéneo con tareas variables

- **Visualización en Tiempo Real:**
  - Representación gráfica del clúster
  - Nodos con sus tareas actuales
  - Métricas actualizadas en tiempo real

- **Métricas Evaluadas:**
  - Makespan (tiempo total)
  - Tareas completadas
  - Utilización promedio de CPU
  - Varianza de carga
  - Latencia media

## 📋 Requisitos

- Python 3.8+
- customtkinter
- pandas
- openpyxl
- numpy

## 🔧 Instalación

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

2. Asegurarse de que el archivo `escenarios_simulados_actualizado.xlsx` esté en la carpeta `data/`

## ▶️ Ejecución

```bash
python main.py
```

O directamente:
```bash
./main.py
```

## 📁 Estructura del Proyecto

```
simulador_balanceo_carga/
├── main.py                          # Punto de entrada
├── requirements.txt                 # Dependencias
├── README.md                        # Documentación
├── data/
│   └── escenarios_simulados_actualizado.xlsx  # Datos de escenarios
├── src/
│   ├── algorithms/
│   │   └── load_balancing.py       # Algoritmos de balanceo
│   ├── simulation/
│   │   ├── node.py                  # Clase Node
│   │   ├── task.py                  # Clase Task
│   │   ├── engine.py                # Motor de simulación
│   │   └── scenario_loader.py      # Cargador de escenarios
│   └── gui/
│       └── main_window.py          # Interfaz gráfica
└── assets/                          # Recursos (futuros)
```

## 🎮 Uso

### Escenarios Definidos

1. Seleccionar un **Algoritmo** (Round-Robin, Least-Loaded, Random o Weighted)
2. Seleccionar un **Escenario** (1, 2, 3 o 4)
3. Presionar **INICIAR** para comenzar la simulación
4. Usar **PAUSAR** para pausar/reanudar
5. Usar **RESET** para reiniciar
6. Usar **FINALIZAR** para ver los resultados finales

### Visualización

- Los nodos se muestran como barras verticales
- Las tareas en proceso se muestran en **verde**
- Las tareas en cola se muestran en **azul**
- La altura de cada bloque representa el trabajo restante

### Métricas

Todas las métricas se actualizan en tiempo real con hasta 6 decimales de precisión:

- **Makespan**: Tiempo total transcurrido desde el inicio
- **Tareas Completadas**: Número de tareas procesadas / total
- **Utilización CPU Media**: Porcentaje promedio de uso de CPU
- **Varianza de Carga**: Medida de balance entre nodos
- **Latencia Media**: Tiempo promedio desde llegada hasta completado

## 🎯 Escenarios Detallados

### Escenario 1: Homogéneo y Uniforme
- **Nodos**: 5 nodos con capacidad 2000 MIPS cada uno
- **Tareas**: 1000 tareas con llegada constante y tamaño uniforme
- **Objetivo**: Evaluar algoritmos en condiciones ideales

### Escenario 2: Heterogéneo y Uniforme
- **Nodos**: 5 nodos con capacidades: 3000, 2500, 2000, 1500, 1000 MIPS
- **Tareas**: 1000 tareas con llegada constante y tamaño uniforme
- **Objetivo**: Evaluar cómo los algoritmos manejan capacidades diferentes

### Escenario 3: Homogéneo con Picos
- **Nodos**: 5 nodos con capacidad 2000 MIPS cada uno
- **Tareas**: 1000 tareas con llegada variable (picos de carga)
- **Objetivo**: Evaluar respuesta a cargas impredecibles

### Escenario 4: Homogéneo con Variabilidad
- **Nodos**: 5 nodos con capacidad 2000 MIPS cada uno
- **Tareas**: 1000 tareas de tamaños variables (small, normal, large)
- **Objetivo**: Evaluar manejo de heterogeneidad en tareas

## 🔬 Algoritmos

### Round-Robin
Asigna tareas de forma cíclica a cada nodo, sin considerar carga actual.
- ✅ Simple y predecible
- ❌ Puede crear desbalance con tareas heterogéneas

### Least-Loaded
Asigna cada tarea al nodo con menor carga absoluta en ese momento.
- ✅ Buen balance en clústers homogéneos
- ❌ No considera capacidad en clústers heterogéneos

### Random
Asignación aleatoria a cualquier nodo.
- ✅ Simplicidad máxima
- ❌ No optimiza balance ni rendimiento

### Weighted (Least-Loaded)
Asigna al nodo con menor carga normalizada (carga/capacidad).
- ✅ Óptimo para clústers heterogéneos
- ✅ Considera capacidad de cada nodo
- ❌ Ligeramente más complejo

## 📊 Formato de Datos

El archivo Excel debe contener:

### Hojas de Escenarios (Escenario1, Escenario2, etc.)
```
arrival_time | required_mips | task_type
0.00         | 874           | normal
0.03         | 1450          | normal
...
```

### Hoja Config
```
scenario    | node_id | node_mips_capacity
Escenario1  | 1       | 2000
Escenario1  | 2       | 2000
...
```

## 🐛 Solución de Problemas

### La ventana no se muestra
- Verificar que customtkinter esté instalado correctamente
- Intentar con Python 3.9 o superior

### Error al cargar escenarios
- Verificar que `escenarios_simulados_actualizado.xlsx` esté en `data/`
- Verificar formato del archivo Excel

### La simulación va muy rápido/lento
- Ajustar `tick_rate` en `SimulationEngine` (línea 22 de engine.py)
- Valor recomendado: 50-100 ms

## 📝 Notas

- La simulación procesa en milisegundos internamente
- Las métricas se muestran en segundos para mejor legibilidad
- El botón FINALIZAR detiene la simulación y muestra resultados
- La visualización se actualiza a ~20 FPS para fluidez

## 🤝 Contribuciones

Este es un proyecto educativo para evaluación de algoritmos de balanceo de carga.

## 📄 Licencia

Proyecto académico - Uso educativo

---

**Desarrollado para el análisis de estrategias de balanceo de carga en sistemas distribuidos**
