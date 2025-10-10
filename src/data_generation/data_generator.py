# src/data_generation/data_generator.py
import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from src.utils.config import ProjectConfig

class PVDataGenerator:
    """Generador de datos sintéticos para gemelo digital PV"""
    
    def __init__(self, config: ProjectConfig):
        self.config = config
        self.dates = self._generate_timestamps()
    
    def _generate_timestamps(self):
        """Generar serie temporal completa"""
        return pd.date_range(
            start=self.config.START_DATE,
            end=self.config.END_DATE,
            freq=self.config.DATA_FREQUENCY
        )
    
    def generate_meteorological_data(self):
        """Generar datos meteorológicos realistas"""
        n = len(self.dates)
        
        # Patrón estacional para irradiación
        day_of_year = self.dates.dayofyear
        seasonal_factor = np.sin(2 * np.pi * (day_of_year - 80) / 365)
        
        # Irradiación global horizontal (W/m²)
        base_irradiance = 800 + 200 * seasonal_factor
        irradiance = np.maximum(0, base_irradiance + np.random.normal(0, 50, n))
        
        # Patrón diurno
        hour_factor = np.where(
            (self.dates.hour >= 6) & (self.dates.hour <= 18),
            np.sin(np.pi * (self.dates.hour - 6) / 12),
            0
        )
        irradiance = irradiance * hour_factor
        
        # Temperatura ambiente (°C)
        temp_base = 20 + 10 * seasonal_factor
        temp_diurnal = 5 * np.sin(2 * np.pi * (self.dates.hour - 6) / 24)
        temperature = temp_base + temp_diurnal + np.random.normal(0, 2, n)
        
        # Velocidad del viento (m/s)
        wind_speed = np.maximum(0, 2 + np.random.exponential(1.5, n))
        
        # Humedad relativa (%)
        humidity = np.clip(60 + 20 * np.sin(2 * np.pi * self.dates.hour / 24) + 
                          np.random.normal(0, 10, n), 20, 95)
        
        return pd.DataFrame({
            'timestamp': self.dates,
            'ghi': irradiance.round(2),
            'ambient_temp': temperature.round(2),
            'wind_speed': wind_speed.round(2),
            'relative_humidity': humidity.round(1)
        })
    
    def generate_complete_dataset(self):
        """Generar dataset completo integrado"""
        print("Generando datos meteorológicos...")
        meteo_data = self.generate_meteorological_data()
        
        # Para simplificar, creamos un dataset básico
        # En una implementación completa, aquí irían todos los métodos
        
        # Simular datos del inversor (simplificado)
        power_output = (meteo_data['ghi'] * self.config.SYSTEM_CAPACITY * 
                       self.config.IDEAL_EFFICIENCY / 1000)
        
        # Añadir algunas anomalías
        anomaly_mask = np.random.random(len(meteo_data)) < 0.01
        power_output[anomaly_mask] = power_output[anomaly_mask] * 0.3
        
        # Crear dataset final
        final_df = meteo_data.copy()
        final_df['ac_power'] = power_output.round(3)
        final_df['simulated_power'] = (power_output * 1.05).round(3)  # +5% para simulación
        
        # Calcular KPIs básicos
        final_df['performance_ratio'] = (final_df['ac_power'] / 
                                       (final_df['ghi'] * self.config.SYSTEM_CAPACITY / 1000)).round(4)
        final_df['performance_index'] = (final_df['ac_power'] / 
                                       final_df['simulated_power']).round(4)
        
        return final_df
    
    def generate_visualizations(self, dataset):
        """Generar visualizaciones básicas"""
        # Configurar estilo
        plt.style.use('default')
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # 1. Evolución temporal de potencia
        axes[0, 0].plot(dataset['timestamp'][:1000], dataset['ac_power'][:1000], 
                       label='Potencia Real', alpha=0.7)
        axes[0, 0].plot(dataset['timestamp'][:1000], dataset['simulated_power'][:1000], 
                       label='Potencia Simulada', alpha=0.7)
        axes[0, 0].set_title('Potencia AC - Primeros 1000 registros')
        axes[0, 0].set_ylabel('Potencia (kW)')
        axes[0, 0].legend()
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # 2. Distribución de Performance Index
        axes[0, 1].hist(dataset['performance_index'], bins=50, alpha=0.7, edgecolor='black')
        axes[0, 1].axvline(dataset['performance_index'].mean(), color='red', 
                          linestyle='--', label=f'Media: {dataset["performance_index"].mean():.3f}')
        axes[0, 1].set_title('Distribución del Performance Index')
        axes[0, 1].set_xlabel('Performance Index')
        axes[0, 1].legend()
        
        # 3. Radiación vs Potencia
        axes[1, 0].scatter(dataset['ghi'], dataset['ac_power'], alpha=0.5, s=1)
        axes[1, 0].set_title('Radiación vs Potencia Generada')
        axes[1, 0].set_xlabel('GHI (W/m²)')
        axes[1, 0].set_ylabel('Potencia AC (kW)')
        
        # 4. Anomalías detectadas
        anomalies = dataset[dataset['performance_index'] < 0.85]
        axes[1, 1].plot(dataset['timestamp'], dataset['performance_index'], 
                       alpha=0.5, label='PI Normal')
        axes[1, 1].scatter(anomalies['timestamp'], anomalies['performance_index'], 
                          color='red', s=10, label='Anomalías (PI < 0.85)')
        axes[1, 1].set_title('Detección de Anomalías')
        axes[1, 1].set_ylabel('Performance Index')
        axes[1, 1].legend()
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(f'{self.config.OUTPUTS_PATH}visualizaciones_dataset.png', 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig