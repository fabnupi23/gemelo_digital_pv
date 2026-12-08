# Gemelo digital de una planta fotovoltaica

Generador de datos sintéticos para el gemelo digital de una planta solar de **100 kWp**. Simula un año completo con registros cada 15 minutos: condiciones meteorológicas, producción del inversor, una simulación de referencia y los indicadores de desempeño que sirven para detectar anomalías.

## Qué genera

| Grupo | Variables |
|---|---|
| Meteorología | irradiancia global horizontal (GHI), temperatura ambiente, velocidad del viento, humedad relativa, nubosidad |
| Inversor | potencia AC y DC, tensión, corriente, frecuencia, temperatura y eficiencia del inversor |
| Simulación | potencia y eficiencia simuladas como referencia teórica |
| Indicadores | performance ratio, performance index, rendimiento, pérdidas, puntaje de anomalía, pérdidas por suciedad, disponibilidad |

Los datos incluyen patrones estacionales y diurnos de irradiancia, pérdidas progresivas por suciedad y fallas inyectadas en el inversor (leves con 0,5 % de probabilidad y severas con 0,1 %), útiles para entrenar y evaluar modelos de detección de anomalías.

## Resultados incluidos

En `data/outputs/`:

- `gemelo_digital_pv_dataset.csv`: dataset completo (35 041 registros, 29 variables).
- `pv_dataset_completo.csv`: versión simplificada generada por `main.py`.
- `resumen_estadistico.csv`: estadística descriptiva.
- `visualizaciones_dataset.png`: gráficos de exploración.

## Stack

Python 3.10+ · pandas · NumPy · Matplotlib · seaborn

## Uso (Windows, CMD)

```cmd
git clone https://github.com/fabnupi23/gemelo_digital_pv.git
cd gemelo_digital_pv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

REM Dataset completo con todas las variables
python generate_dataset.py

REM Versión modular (src/) con resumen y visualizaciones
python main.py
```

En Linux o macOS active el entorno con `source venv/bin/activate`.

## Pruebas

```cmd
python -m unittest discover -s tests
```

Verifican las columnas, la cantidad de registros, que no haya valores físicos negativos, que la potencia no supere la capacidad nominal y que el índice de desempeño quede en rango.

## Estructura

```
generate_dataset.py          Generador completo (meteorología, inversor, simulación, KPIs)
main.py                      Ejecución de la versión modular
src/data_generation/         Generador modular de datos
src/utils/config.py          Parámetros de la planta y de la simulación
notebooks/                   Exploración de datos
tests/                       Pruebas unitarias
data/outputs/                Datasets y gráficos generados
```

## Próximos pasos

- Modelos de detección de anomalías sobre el dataset.
- Dashboard de monitoreo.

## Autor

Fabián Núñez · [@fabnupi23](https://github.com/fabnupi23)
