import pandas as pd
import numpy as np

class DataCleaner:
    def __init__(self, df):
        self.df = df.copy()
        self.original_shape = df.shape
        self.cleaning_log = []
    
    def detect_column_types(self):
        column_types = {
            'numeric': [],
            'datetime': [],
            'categorical': []
        }
        
        for col in self.df.columns:
            if pd.api.types.is_numeric_dtype(self.df[col]):
                column_types['numeric'].append(col)
            elif pd.api.types.is_datetime64_any_dtype(self.df[col]):
                column_types['datetime'].append(col)
            else:
                try:
                    pd.to_datetime(self.df[col], errors='raise')
                    column_types['datetime'].append(col)
                except:
                    column_types['categorical'].append(col)
        
        return column_types
    
    def remove_duplicates(self, keep='first'):
        before = len(self.df)
        self.df = self.df.drop_duplicates(keep=keep)
        after = len(self.df)
        removed = before - after
        
        if removed > 0:
            self.cleaning_log.append(f"Removed {removed} duplicate rows (kept {keep})")
        
        return removed
    
    def handle_missing_values(self, config):
        threshold = config.get('drop_threshold', 50) / 100
        missing_pct = self.df.isnull().sum() / len(self.df)
        cols_to_drop = missing_pct[missing_pct > threshold].index.tolist()
        
        if cols_to_drop:
            self.df = self.df.drop(columns=cols_to_drop)
            self.cleaning_log.append(f"Dropped {len(cols_to_drop)} columns with >{config.get('drop_threshold', 50)}% missing values")
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        numeric_strategy = config.get('numeric_strategy', 'mean')
        
        for col in numeric_cols:
            if self.df[col].isnull().any():
                if numeric_strategy == 'mean':
                    fill_value = self.df[col].mean()
                elif numeric_strategy == 'median':
                    fill_value = self.df[col].median()
                elif numeric_strategy == 'mode':
                    fill_value = self.df[col].mode()[0] if not self.df[col].mode().empty else 0
                else:
                    fill_value = config.get('numeric_fill_value', 0)
                
                self.df[col].fillna(fill_value, inplace=True)
                self.cleaning_log.append(f"Filled {col} with {numeric_strategy}: {fill_value:.2f}")
        
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        categorical_strategy = config.get('categorical_strategy', 'mode')
        
        for col in categorical_cols:
            if self.df[col].isnull().any():
                if categorical_strategy == 'mode':
                    fill_value = self.df[col].mode()[0] if not self.df[col].mode().empty else 'Unknown'
                else:
                    fill_value = config.get('categorical_fill_value', 'Unknown')
                
                self.df[col].fillna(fill_value, inplace=True)
                self.cleaning_log.append(f"Filled {col} with: {fill_value}")
        
        return self.df
    
    def convert_datetime_columns(self, date_columns=None):
        if date_columns is None:
            date_columns = []
            for col in self.df.select_dtypes(include=['object']).columns:
                try:
                    pd.to_datetime(self.df[col].head(100), errors='raise')
                    date_columns.append(col)
                except:
                    pass
        
        for col in date_columns:
            try:
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                self.cleaning_log.append(f"Converted {col} to datetime")
            except:
                pass
        
        return date_columns
    
    def get_statistical_summary(self):
        summary = {
            'shape': {
                'rows': int(self.df.shape[0]),
                'columns': int(self.df.shape[1])
            },
            'columns': {}
        }
        
        for col in self.df.columns:
            col_summary = {
                'type': str(self.df[col].dtype),
                'count': int(self.df[col].count()),
                'missing': int(self.df[col].isnull().sum()),
                'unique': int(self.df[col].nunique())
            }
            
            if pd.api.types.is_numeric_dtype(self.df[col]):
                col_summary.update({
                    'mean': float(self.df[col].mean()) if not pd.isna(self.df[col].mean()) else None,
                    'median': float(self.df[col].median()) if not pd.isna(self.df[col].median()) else None,
                    'std': float(self.df[col].std()) if not pd.isna(self.df[col].std()) else None,
                    'min': float(self.df[col].min()) if not pd.isna(self.df[col].min()) else None,
                    'max': float(self.df[col].max()) if not pd.isna(self.df[col].max()) else None,
                })
            else:
                mode_val = self.df[col].mode()[0] if not self.df[col].mode().empty else None
                top_values = self.df[col].value_counts().head(5).to_dict()
                col_summary.update({
                    'mode': str(mode_val) if mode_val is not None else None,
                    'top_values': {str(k): int(v) for k, v in top_values.items()}
                })
            
            summary['columns'][col] = col_summary
        
        summary['cleaning_log'] = self.cleaning_log
        
        return summary
    
    def get_cleaned_dataframe(self):
        return self.df