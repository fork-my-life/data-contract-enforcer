"""Data contract validation logic."""
import pandas as pd
from typing import Dict
from .models import DataContract, ValidationResult
from .loader import DataLoader


class DataContractValidator:
    """Validates data against contracts."""
    
    def __init__(self):
        self.data_loader = DataLoader()
    
    def validate(self, contract: DataContract, data_path: str) -> ValidationResult:
        """Validate data against a contract."""
        result = ValidationResult(
            contract_name=contract.name,
            source_path=data_path,
            is_valid=True
        )
        
        try:
            # Load the data
            df = self.data_loader.load_csv(data_path)
            actual_schema = self.data_loader.infer_schema(df)
            
            # Validate schema
            self._validate_schema(contract, df, actual_schema, result)
            
            # Add summary information
            result.summary = {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "contract_columns": len(contract.columns),
            }
            
        except Exception as e:
            result.is_valid = False
            result.errors.append(f"Failed to load or process data: {str(e)}")
        
        return result
    
    def _validate_schema(self, contract: DataContract, df: pd.DataFrame, 
                        actual_schema: Dict[str, str], result: ValidationResult):
        """Validate the schema against the contract."""
        expected_columns = {col.name: col for col in contract.columns}
        actual_columns = set(df.columns)
        
        # Check for missing required columns
        for col_name, col_contract in expected_columns.items():
            if col_name not in actual_columns:
                if col_contract.required:
                    result.errors.append(f"Missing required column: {col_name}")
                    result.is_valid = False
                else:
                    result.warnings.append(f"Missing optional column: {col_name}")
        
        # Check for unexpected columns
        expected_column_names = set(expected_columns.keys())
        unexpected_columns = actual_columns - expected_column_names
        for col_name in unexpected_columns:
            result.warnings.append(f"Unexpected column found: {col_name}")
        
        # Validate column types
        for col_name in actual_columns.intersection(expected_column_names):
            expected_type = expected_columns[col_name].type.lower()
            actual_type = actual_schema[col_name].lower()
            
            if not self._types_compatible(expected_type, actual_type):
                result.errors.append(
                    f"Column '{col_name}' type mismatch: "
                    f"expected {expected_type}, got {actual_type}"
                )
                result.is_valid = False
    
    def _types_compatible(self, expected: str, actual: str) -> bool:
        """Check if actual type is compatible with expected type."""
        type_mappings = {
            'string': ['string'],
            'integer': ['integer'],
            'float': ['float', 'integer'],
            'boolean': ['boolean'],
            'datetime': ['datetime'],
        }
        
        expected_types = type_mappings.get(expected, [expected])
        return actual in expected_types
