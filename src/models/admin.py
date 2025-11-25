from dataclasses import dataclass
from datetime import datetime
from typing import List


@dataclass
class Admin:
    email: str
    password_hash: str
    roles: List[str]
    created_at: datetime
    updated_at: datetime

    def to_dict(self):
        return {
            "email": self.email,
            "password_hash": self.password_hash,
            "roles": self.roles,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }