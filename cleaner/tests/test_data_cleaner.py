import unittest
import pandas as pd
import numpy as np
from cleaner.utils.data_cleaner import DataCleaner

class TestDataCleaner(unittest.TestCase):
    def setUp(self):
        # Create sample dataframe
        self.df = pd.DataFrame({
            'id': [1, 2, 3, 4, 5, 5, 6],
            'name': ['Alice', 'Bob', None, 'David', 'Eve', 'Eve', 'Frank'],
            'age': [25, 30, 35, None, 28, 28, 45],
            'salary': [50000, 60000, 75000, 80000, 55000, 55000, 90000],
            'date': ['2023-01-01', '2023-02-01', '2023-03-01', '2023-04-01', '2023-05-01', '2023-05-01', '2023-06-01']
        })
    
    def test_remove_duplicates(self):
        cleaner = DataCleaner(self.df)
        removed = cleaner.remove_duplicates(keep='first')
        self.assertEqual(removed, 1)
        self.assertEqual(len(cleaner.df), 6)
    
    def test_detect_column_types(self):
        cleaner = DataCleaner(self.df)
        types = cleaner.detect_column_types()
        self.assertIn('id', types['numeric'])
        self.assertIn('age', types['numeric'])
        self.assertIn('name', types['categorical'])
    
    def test_handle_missing_values_mean(self):
        cleaner = DataCleaner(self.df)
        config = {
            'drop_threshold': 50,
            'numeric_strategy': 'mean',
            'categorical_strategy': 'mode'
        }
        cleaner.handle_missing_values(config)
        self.assertFalse(cleaner.df['age'].isnull().any())
        self.assertFalse(cleaner.df['name'].isnull().any())
    
    def test_handle_missing_values_median(self):
        cleaner = DataCleaner(self.df)
        config = {
            'drop_threshold': 50,
            'numeric_strategy': 'median',
            'categorical_strategy': 'mode'
        }
        cleaner.handle_missing_values(config)
        self.assertFalse(cleaner.df['age'].isnull().any())
    
    def test_convert_datetime_columns(self):
        cleaner = DataCleaner(self.df)
        date_cols = cleaner.convert_datetime_columns()
        self.assertIn('date', date_cols)
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(cleaner.df['date']))
    
    def test_statistical_summary(self):
        cleaner = DataCleaner(self.df)
        summary = cleaner.get_statistical_summary()
        self.assertIn('shape', summary)
        self.assertIn('columns', summary)
        self.assertEqual(summary['shape']['rows'], 7)
        self.assertEqual(summary['shape']['columns'], 5)

if __name__ == '__main__':
    unittest.main()