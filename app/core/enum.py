import enum


class AccountRole(str, enum.Enum):
    """Authorization roles matching auth-service JWT claims."""

    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class TokenType(str, enum.Enum):
    """JWT token types."""

    ACCESS = "access"
    REFRESH = "refresh"


class StockMovementType(str, enum.Enum):
    """Types of inventory stock movements."""

    IN = "in"
    OUT = "out"
    TRANSFER = "transfer"
    ADJUSTMENT = "adjustment"
