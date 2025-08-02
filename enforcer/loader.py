"""Data and contract loading utilities."""
import yaml
import pandas as pd
from pathlib import Path
from typing import Dict
from .models import DataContract


class ContractLoader:
    """Loads and parses data contracts from YAML files."""
    
    @staticmethod
    def load_contract(contract_path: str) -> DataContract:
        """Load a data contract from a YAML file."""
        path = Path(contract_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Contract file not found: {contract_path}")
        
        with open(path, 'r', encoding='utf-8') as file:
            contract_data = yaml.safe_load(file)
        
        return DataContract(**contract_data)


class DataLoader:
    """Loads data from various sources."""
    
    @staticmethod
    def load_csv(data_path: str) -> pd.DataFrame:
        """Load data from a CSV file."""
        path = Path(data_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {data_path}")
        
        return pd.read_csv(path)
    
    @staticmethod
    def infer_schema(df: pd.DataFrame) -> Dict[str, str]:
        """Infer schema from a pandas DataFrame."""
        schema = {}
        
        for column in df.columns:
            dtype = df[column].dtype
            
            if dtype == 'object':
                schema[column] = 'string'
            elif dtype in ['int64', 'int32', 'int16', 'int8']:
                schema[column] = 'integer'
            elif dtype in ['float64', 'float32']:
                schema[column] = 'float'
            elif dtype == 'bool':
                schema[column] = 'boolean'
            else:
                schema[column] = 'string'
        
        return schema
