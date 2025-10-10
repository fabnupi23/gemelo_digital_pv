# tests/test_data_generation.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

import unittest
from src.data_generation.data_generator import PVDataGenerator
from src.utils.config import ProjectConfig

class TestDataGeneration(unittest.TestCase):
    def test_dataset_creation(self):
        config = ProjectConfig()
        generator = PVDataGenerator(config)
        # ... tests