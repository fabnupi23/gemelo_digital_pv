# src/utils/config.py
class ProjectConfig:
    """Configuración del proyecto gemelo digital PV"""
    
    # Parámetros del sistema FV
    SYSTEM_CAPACITY = 100  # kWp
    INVERTER_EFFICIENCY = 0.97
    IDEAL_EFFICIENCY = 0.88
    TEMP_COEFFICIENT = -0.004  # %/°C
    
    # Parámetros de simulación
    START_DATE = "2024-01-01"
    END_DATE = "2024-12-31"
    DATA_FREQUENCY = "15min"  # 15 minutos ("15T" ya no es válido en pandas recientes)
    
    # Rutas de archivos
    DATA_PATH = "data/"
    RAW_DATA_PATH = "data/raw/"
    PROCESSED_DATA_PATH = "data/processed/"
    OUTPUTS_PATH = "data/outputs/"
    
    # Umbrales para anomalías
    ANOMALY_THRESHOLD_LOW = 0.85
    ANOMALY_THRESHOLD_HIGH = 0.95