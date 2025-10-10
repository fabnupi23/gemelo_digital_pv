# main.py
import sys
import os
import pandas as pd

# Añadir src al path para imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_generation.data_generator import PVDataGenerator
from src.utils.config import ProjectConfig

def main():
    """Función principal para ejecutar el proyecto completo"""
    print("=" * 60)
    print("   GEMELO DIGITAL - SISTEMA FOTOVOLTAICO")
    print("=" * 60)
    
    try:
        # 1. Configuración inicial
        print("Inicializando configuración...")
        config = ProjectConfig()
        
        # 2. Crear generador de datos
        print("Configurando generador de datos...")
        generator = PVDataGenerator(config)
        
        # 3. Generar dataset completo
        print("Generando dataset sintético...")
        dataset = generator.generate_complete_dataset()
        
        # 4. Exportar resultados
        print("Exportando datos...")
        
        # Crear directorios si no existen
        os.makedirs(config.OUTPUTS_PATH, exist_ok=True)
        
        # Exportar dataset completo
        output_file = f"{config.OUTPUTS_PATH}pv_dataset_completo.csv"
        dataset.to_csv(output_file, index=False)
        
        # 5. Generar resumen estadístico
        print("Generando análisis estadístico...")
        summary = dataset.describe()
        summary.to_csv(f"{config.OUTPUTS_PATH}resumen_estadistico.csv")
        
        # 6. Generar visualizaciones
        print("Generando visualizaciones...")
        generator.generate_visualizations(dataset)
        
        # 7. Mostrar resultados
        print("\n" + "=" * 60)
        print("EJECUCIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 60)
        print(f"Dataset guardado en: {output_file}")
        print(f"Registros generados: {len(dataset):,}")
        print(f"Período: {dataset['timestamp'].min()} a {dataset['timestamp'].max()}")
        print(f"Potencia máxima: {dataset['ac_power'].max():.2f} kW")
        print(f"Anomalías detectadas: {len(dataset[dataset['performance_index'] < 0.85])}")
        print(f"Performance Index promedio: {dataset['performance_index'].mean():.3f}")
        
        # Mostrar primeras filas
        print("\nPrimeras 5 filas del dataset:")
        print(dataset.head())
        
    except Exception as e:
        print(f"Error durante la ejecución: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()