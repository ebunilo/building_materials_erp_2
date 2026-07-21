from __future__ import annotations

import enum


class UserType(str, enum.Enum):
    EMPLOYEE = "EMPLOYEE"
    CUSTOMER = "CUSTOMER"
    SUPPLIER = "SUPPLIER"
    FUEL_STATION = "FUEL_STATION"
    TRANSPORT_CONTRACTOR = "TRANSPORT_CONTRACTOR"
    ADMINISTRATOR = "ADMINISTRATOR"


class UserStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    LOCKED = "LOCKED"


class RoleStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
