"""Pydantic models for data contracts."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ColumnContract(BaseModel):
    """Schema for a single column contract."""
    name: str
    type: str
    required: bool = True
    description: Optional[str] = None
    constraints: Optional[Dict[str, Any]] = None


class DataContract(BaseModel):
    """Schema for a complete data contract."""
    name: str
    version: str
    description: Optional[str] = None
    owner: Optional[str] = None
    columns: List[ColumnContract]


class ValidationResult(BaseModel):
    """Result of a data contract validation."""
    contract_name: str
    source_path: str
    is_valid: bool
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    summary: Dict[str, Any] = Field(default_factory=dict)
