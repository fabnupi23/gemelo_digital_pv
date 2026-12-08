import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_generation.data_generator import PVDataGenerator
from src.utils.config import ProjectConfig


class TestDataGeneration(unittest.TestCase):
    """Pruebas del generador de datos sintéticos del gemelo digital FV."""

    @classmethod
    def setUpClass(cls):
        cls.config = ProjectConfig()
        cls.dataset = PVDataGenerator(cls.config).generate_complete_dataset()

    def test_columnas_esperadas(self):
        esperadas = {
            'timestamp', 'ghi', 'ambient_temp', 'wind_speed', 'relative_humidity',
            'ac_power', 'simulated_power', 'performance_ratio', 'performance_index',
        }
        self.assertTrue(esperadas.issubset(self.dataset.columns))

    def test_un_anio_cada_15_minutos(self):
        # Del 2024-01-01 00:00 al 2024-12-31 00:00: 365 días x 96 registros + el instante final
        self.assertEqual(len(self.dataset), 365 * 96 + 1)

    def test_valores_fisicos_no_negativos(self):
        self.assertTrue((self.dataset['ghi'] >= 0).all())
        self.assertTrue((self.dataset['ac_power'] >= 0).all())

    def test_potencia_acotada_por_capacidad(self):
        # Margen del 20 % sobre la capacidad nominal por picos aleatorios de irradiancia
        self.assertLessEqual(self.dataset['ac_power'].max(), self.config.SYSTEM_CAPACITY * 1.2)

    def test_indice_de_desempeno_en_rango_durante_el_dia(self):
        dia = self.dataset[self.dataset['simulated_power'] > 0]
        self.assertTrue(dia['performance_index'].between(0, 1).all())


if __name__ == '__main__':
    unittest.main()
