# generate_dataset.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import matplotlib.pyplot as plt
import seaborn as sns

class PVDatasetGenerator:
    """Generador completo de dataset para gemelo digital fotovoltaico"""
    
    def __init__(self):
        self.config = {
            'system_capacity': 100,  # kWp
            'inverter_efficiency': 0.97,
            'ideal_efficiency': 0.88,
            'temp_coefficient': -0.004,
            'start_date': '2024-01-01',
            'end_date': '2024-12-31',
            'data_frequency': '15min'  # CORREGIDO: 'min' en lugar de 'T'
        }
        
        # Generar timestamps
        self.dates = pd.date_range(
            start=self.config['start_date'],
            end=self.config['end_date'],
            freq=self.config['data_frequency']
        )
        
    def generate_meteorological_data(self):
        """Generar datos meteorológicos realistas con patrones estacionales"""
        print("Generando datos meteorológicos...")
        n = len(self.dates)
        
        # Patrón estacional
        day_of_year = self.dates.dayofyear
        seasonal_factor = np.sin(2 * np.pi * (day_of_year - 80) / 365)
        
        # 1. Irradiación Global Horizontal (GHI)
        base_irradiance = 800 + 200 * seasonal_factor
        irradiance = np.maximum(0, base_irradiance + np.random.normal(0, 50, n))
        
        # Patrón diurno
        hour_factor = np.where(
            (self.dates.hour >= 6) & (self.dates.hour <= 18),
            np.sin(np.pi * (self.dates.hour - 6) / 12),
            0
        )
        irradiance = irradiance * hour_factor
        
        # 2. Temperatura ambiente
        temp_base = 20 + 10 * seasonal_factor
        temp_diurnal = 5 * np.sin(2 * np.pi * (self.dates.hour - 6) / 24)
        temperature = temp_base + temp_diurnal + np.random.normal(0, 2, n)
        
        # 3. Velocidad del viento
        wind_speed = np.maximum(0, 2 + np.random.exponential(1.5, n))
        
        # 4. Humedad relativa
        humidity = np.clip(60 + 20 * np.sin(2 * np.pi * self.dates.hour / 24) + 
                          np.random.normal(0, 10, n), 20, 95)
        
        meteo_df = pd.DataFrame({
            'timestamp': self.dates,
            'ghi': irradiance.round(2),
            'ambient_temp': temperature.round(2),
            'wind_speed': wind_speed.round(2),
            'relative_humidity': humidity.round(1),
            'cloud_cover': np.clip(np.random.beta(2, 5, n) * 100, 0, 100).round(1)
        })
        
        return meteo_df
    
    def generate_inverter_data(self, meteo_data):
        """Generar datos del inversor con fallas y anomalías realistas"""
        print("Generando datos del inversor...")
        n = len(meteo_data)
        system_capacity = self.config['system_capacity']
        
        # Generación esperada en condiciones normales
        expected_power = (meteo_data['ghi'].values * system_capacity * 
                         self.config['ideal_efficiency'] / 1000)
        
        power_output = expected_power.copy()
        
        # 1. PÉRDIDAS POR ENSUCIAMIENTO PROGRESIVO
        soiling_progression = np.minimum(self.dates.dayofyear / 365 * 0.08, 0.08)
        soiling_loss = expected_power * soiling_progression
        power_output -= soiling_loss
        
        # 2. FALLAS ALEATORIAS DEL SISTEMA
        # Fallas leves (0.5% de probabilidad)
        mild_faults = np.random.random(n) < 0.005
        power_output[mild_faults] = power_output[mild_faults] * np.random.uniform(0.5, 0.8, mild_faults.sum())
        
        # Fallas severas (0.1% de probabilidad)
        severe_faults = np.random.random(n) < 0.001
        power_output[severe_faults] = power_output[severe_faults] * np.random.uniform(0.1, 0.3, severe_faults.sum())
        
        # 3. DEGRADACIÓN POR TEMPERATURA
        temp_loss = np.maximum(0, meteo_data['ambient_temp'].values - 25) * \
                   self.config['temp_coefficient'] * expected_power
        power_output += temp_loss
        
        # 4. PÉRDIDAS NOCTURNAS (debe ser 0 de noche)
        night_mask = meteo_data['ghi'] < 10
        power_output[night_mask] = 0
        
        # Asegurar valores no negativos
        power_output = np.maximum(0, power_output)
        
        # Añadir ruido de medición
        power_output = power_output + np.random.normal(0, 0.05, n)
        
        # Generar datos eléctricos
        dc_voltage = 500 + np.random.normal(0, 10, n)
        dc_current = np.where(power_output > 0, power_output * 1000 / dc_voltage, 0)
        
        inverter_df = pd.DataFrame({
            'timestamp': self.dates,
            'ac_power': power_output.round(3),
            'dc_power': (power_output / self.config['inverter_efficiency']).round(3),
            'dc_voltage': dc_voltage.round(1),
            'dc_current': dc_current.round(2),
            'ac_voltage': (220 + np.random.normal(0, 2, n)).round(1),
            'frequency': (60 + np.random.normal(0, 0.1, n)).round(2),
            'inverter_temp': (meteo_data['ambient_temp'] + np.random.exponential(5, n)).round(1),
            'inverter_efficiency': (power_output / (power_output / self.config['inverter_efficiency'])).round(4)
        })
        
        return inverter_df
    
    def generate_trnsys_simulation(self, meteo_data):
        """Generar datos de simulación TRNSYS (condiciones ideales)"""
        print("Generando simulación TRNSYS...")
        n = len(meteo_data)
        system_capacity = self.config['system_capacity']
        
        # Condiciones ideales sin fallas
        ideal_efficiency = 0.88
        
        # Generación ideal
        ideal_power = (meteo_data['ghi'].values * system_capacity * 
                      ideal_efficiency / 1000)
        
        # Pérdidas por temperatura en modelo físico
        temp_loss_factor = np.maximum(0, meteo_data['ambient_temp'].values - 25) * -0.0035
        ideal_power = ideal_power * (1 + temp_loss_factor)
        
        # Pérdidas por ángulo de incidencia
        incidence_loss = np.where(
            (self.dates.hour >= 8) & (self.dates.hour <= 16),
            0.98,  # Mínimas pérdidas en horas pico
            0.92   # Mayores pérdidas en horas con ángulo bajo
        )
        
        ideal_power = ideal_power * incidence_loss
        
        # Asegurar 0 de noche
        night_mask = meteo_data['ghi'] < 10
        ideal_power[night_mask] = 0
        
        # CORREGIDO: Evitar división por cero
        performance_ratio_ideal = np.zeros(n)
        valid_mask = (meteo_data['ghi'] > 10) & (ideal_power > 0)
        performance_ratio_ideal[valid_mask] = (
            ideal_power[valid_mask] / 
            (meteo_data['ghi'].values[valid_mask] * system_capacity / 1000)
        ).round(4)
        
        trnsys_df = pd.DataFrame({
            'timestamp': self.dates,
            'simulated_power': np.maximum(0, ideal_power).round(3),
            'simulated_efficiency': ideal_efficiency,
            'performance_ratio_ideal': performance_ratio_ideal,
            'simulated_energy': (ideal_power * 0.25).round(3)  # kWh en 15 minutos
        })
        
        return trnsys_df
    
    def calculate_kpis(self, inverter_data, trnsys_data, meteo_data):
        """Calcular KPIs y métricas de performance"""
        print("Calculando KPIs...")
        
        system_capacity = self.config['system_capacity']
        n = len(inverter_data)
        
        # 1. Performance Ratio (PR) según IEC 61724-1
        expected_energy = meteo_data['ghi'] * system_capacity / 1000 * 0.25  # kWh en 15 min
        measured_energy = inverter_data['ac_power'] * 0.25
        
        performance_ratio = np.zeros(n)
        valid_pr_mask = expected_energy > 0
        performance_ratio[valid_pr_mask] = (
            measured_energy[valid_pr_mask] / expected_energy[valid_pr_mask]
        ).round(4)
        
        # 2. Performance Index (PI) - Métrica clave del gemelo digital
        performance_index = np.zeros(n)
        valid_pi_mask = trnsys_data['simulated_power'] > 0
        performance_index[valid_pi_mask] = (
            inverter_data['ac_power'][valid_pi_mask] / 
            trnsys_data['simulated_power'][valid_pi_mask]
        ).round(4)
        
        # 3. Yield (kWh/kWp)
        yield_actual = (measured_energy / system_capacity).round(4)
        
        # 4. Pérdidas totales
        losses = (trnsys_data['simulated_power'] - inverter_data['ac_power']).round(3)
        
        # 5. Clasificación de anomalías
        anomaly_score = np.zeros(n)
        
        # Detectar patrones de falla
        low_power_high_irradiance = (performance_index < 0.85) & (meteo_data['ghi'] > 500)
        zero_power_daylight = (inverter_data['ac_power'] < 0.1) & (meteo_data['ghi'] > 100)
        voltage_anomalies = (inverter_data['dc_voltage'] < 450) | (inverter_data['dc_voltage'] > 550)
        
        anomaly_score[low_power_high_irradiance] = 1  # Anomalía moderada
        anomaly_score[zero_power_daylight] = 2        # Fallo severo
        anomaly_score[voltage_anomalies] = 1          # Anomalía eléctrica
        
        # 6. Estimación de pérdidas por ensuciamiento
        soiling_loss_estimate = np.maximum(0, (trnsys_data['simulated_power'] - inverter_data['ac_power']) * 0.3).round(3)
        
        kpis_df = pd.DataFrame({
            'timestamp': self.dates,
            'performance_ratio': performance_ratio,
            'performance_index': performance_index,
            'yield_actual': yield_actual,
            'losses': losses,
            'anomaly_score': anomaly_score.astype(int),
            'soiling_loss_estimate': soiling_loss_estimate,
            'availability': np.where(meteo_data['ghi'] > 10, 1, 0)  # Disponibilidad diurna
        })
        
        return kpis_df
    
    def create_final_dataset(self):
        """Crear dataset final integrado"""
        print("Iniciando generación del dataset completo...")
        
        # Generar todos los componentes
        meteo_data = self.generate_meteorological_data()
        inverter_data = self.generate_inverter_data(meteo_data)
        trnsys_data = self.generate_trnsys_simulation(meteo_data)
        kpis_data = self.calculate_kpis(inverter_data, trnsys_data, meteo_data)
        
        # Combinar todos los datasets
        print("Integrando datasets...")
        final_df = meteo_data.merge(inverter_data, on='timestamp', suffixes=('', '_inv'))
        final_df = final_df.merge(trnsys_data, on='timestamp')
        final_df = final_df.merge(kpis_data, on='timestamp')
        
        # Añadir características temporales
        final_df['hour'] = final_df['timestamp'].dt.hour
        final_df['day_of_year'] = final_df['timestamp'].dt.dayofyear
        final_df['month'] = final_df['timestamp'].dt.month
        final_df['day_of_week'] = final_df['timestamp'].dt.dayofweek
        final_df['is_daylight'] = ((final_df['hour'] >= 6) & (final_df['hour'] <= 18)).astype(int)
        final_df['season'] = ((final_df['month'] % 12 + 3) // 3)  # 1: Invierno, 2: Primavera, etc.
        
        # Reordenar columnas para mejor organización
        column_order = [
            'timestamp', 'hour', 'day_of_year', 'month', 'season', 'is_daylight',
            'ghi', 'ambient_temp', 'wind_speed', 'relative_humidity', 'cloud_cover',
            'ac_power', 'dc_power', 'dc_voltage', 'dc_current', 'ac_voltage', 
            'frequency', 'inverter_temp', 'inverter_efficiency',
            'simulated_power', 'simulated_efficiency', 'performance_ratio_ideal',
            'performance_ratio', 'performance_index', 'yield_actual', 
            'losses', 'anomaly_score', 'soiling_loss_estimate', 'availability'
        ]
        
        final_df = final_df[column_order]
        
        return final_df
    
    def generate_analysis_report(self, dataset):
        """Generar reporte de análisis del dataset"""
        print("Generando reporte de análisis...")
        
        # CORREGIDO: Usar round() de Python en lugar de método de float
        total_anomalies = len(dataset[dataset['anomaly_score'] > 0])
        anomaly_rate = (total_anomalies / len(dataset)) * 100
        
        report = {
            'general_info': {
                'total_records': len(dataset),
                'date_range': f"{dataset['timestamp'].min()} to {dataset['timestamp'].max()}",
                'data_frequency': '15 minutes',
                'total_days': (dataset['timestamp'].max() - dataset['timestamp'].min()).days
            },
            'system_performance': {
                'total_energy_produced_kwh': round((dataset['ac_power'] * 0.25).sum(), 2),
                'total_energy_simulated_kwh': round((dataset['simulated_power'] * 0.25).sum(), 2),
                'average_performance_ratio': round(dataset['performance_ratio'].mean(), 4),
                'average_performance_index': round(dataset['performance_index'].mean(), 4),
                'system_capacity_kwp': self.config['system_capacity']
            },
            'anomalies_detected': {
                'total_anomalies': total_anomalies,
                'moderate_anomalies': len(dataset[dataset['anomaly_score'] == 1]),
                'severe_anomalies': len(dataset[dataset['anomaly_score'] == 2]),
                'anomaly_rate_percent': round(anomaly_rate, 2)  # CORREGIDO
            },
            'meteorological_stats': {
                'max_ghi_wm2': round(dataset['ghi'].max(), 1),
                'avg_ghi_daylight': round(dataset[dataset['is_daylight'] == 1]['ghi'].mean(), 1),
                'avg_temperature_c': round(dataset['ambient_temp'].mean(), 1),
                'max_temperature_c': round(dataset['ambient_temp'].max(), 1),
                'min_temperature_c': round(dataset['ambient_temp'].min(), 1)
            }
        }
        
        return report
    
    def save_dataset(self, dataset, filename="pv_gemelo_digital_dataset.csv"):
        """Guardar dataset en archivo CSV"""
        print(f"Guardando dataset en {filename}...")
        
        # Crear directorio si no existe
        os.makedirs('data/outputs', exist_ok=True)
        
        filepath = f"data/outputs/{filename}"
        dataset.to_csv(filepath, index=False)
        
        file_size = os.path.getsize(filepath) / (1024*1024)
        print(f"Dataset guardado exitosamente: {filepath}")
        print(f"Tamaño del archivo: {file_size:.2f} MB")
        
        return filepath

def main():
    """Función principal para ejecutar la generación del dataset"""
    print("=" * 70)
    print("           GENERADOR DE DATASET - GEMELO DIGITAL FV")
    print("=" * 70)
    
    try:
        # Inicializar generador
        generator = PVDatasetGenerator()
        
        # Generar dataset completo
        dataset = generator.create_final_dataset()
        
        # Generar reporte
        report = generator.generate_analysis_report(dataset)
        
        # Guardar dataset
        csv_file = generator.save_dataset(dataset, "gemelo_digital_pv_dataset.csv")
        
        # Mostrar resultados
        print("\n" + "=" * 70)
        print("                 RESUMEN EJECUCIÓN")
        print("=" * 70)
        
        print(f"Período: {report['general_info']['date_range']}")
        print(f"Registros totales: {report['general_info']['total_records']:,}")
        print(f"Energía total producida: {report['system_performance']['total_energy_produced_kwh']:,.0f} kWh")
        print(f"Performance Ratio promedio: {report['system_performance']['average_performance_ratio']}")
        print(f"Performance Index promedio: {report['system_performance']['average_performance_index']}")
        print(f"Anomalías detectadas: {report['anomalies_detected']['total_anomalies']} ({report['anomalies_detected']['anomaly_rate_percent']}%)")
        print(f"Temperatura promedio: {report['meteorological_stats']['avg_temperature_c']}°C")
        print(f"Radiación máxima: {report['meteorological_stats']['max_ghi_wm2']:.0f} W/m²")
        
        print(f"\nArchivo guardado: {csv_file}")
        
        # Mostrar primeras filas
        print("\nPrimeras 5 filas del dataset:")
        print(dataset.head())
        
        print("\nGeneración completada exitosamente!")
        
    except Exception as e:
        print(f"Error durante la generación: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()