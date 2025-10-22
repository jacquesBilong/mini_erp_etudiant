# models.py
# -----------------
# Data models for the Mini ERP Étudiant project.
# These are simple dataclasses used for typing and clarity.
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Product:
    id: Optional[int]
    name: str
    category: str
    quantity: int
    price: float
    created_at: datetime
    updated_at: datetime

@dataclass
class Task:
    id: Optional[int]
    description: str
    assignee: str
    status: str  # e.g., "À faire", "En cours", "Terminé"
    created_at: datetime
    updated_at: datetime
