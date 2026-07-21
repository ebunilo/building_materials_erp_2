"""
Seed data for identity module.
Seeds all canonical roles and permissions into the database.
Idempotent — safe to run multiple times.
"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models.user import Permission, Role
from app.modules.identity.repositories import PermissionRepository, RoleRepository

# ---------------------------------------------------------------------------
# Canonical roles (from ERD §28)
# ---------------------------------------------------------------------------
SEED_ROLES = [
    {"code": "SYSTEM_ADMIN", "name": "System Administrator", "description": "Full system access"},
    {"code": "MANAGEMENT", "name": "Management", "description": "Read-only visibility across all modules"},
    {"code": "PURCHASE_MANAGER", "name": "Purchase Manager", "description": "Procurement, RFQ, PO, imports"},
    {"code": "CUSTOMER_CARE", "name": "Customer Care", "description": "Customers, quotations, invoices"},
    {"code": "SALES_OFFICER", "name": "Sales Officer", "description": "Sales and quotations"},
    {"code": "ACCOUNTANT", "name": "Accountant", "description": "Payments, journals, reconciliation"},
    {"code": "FINANCE_MANAGER", "name": "Finance Manager", "description": "Financial approval and reporting"},
    {"code": "STORE_MAN", "name": "Store Man", "description": "Goods receipt and store release"},
    {"code": "TRANSPORT_MANAGER", "name": "Transport Manager", "description": "Fleet, fuel, drivers, trips"},
    {"code": "HR_OFFICER", "name": "HR Officer", "description": "Employees and daily workers"},
    {"code": "PAYROLL_OFFICER", "name": "Payroll Officer", "description": "Payroll processing"},
    {"code": "ASSET_MANAGER", "name": "Asset Manager", "description": "Assets and maintenance"},
    {"code": "AUDITOR", "name": "Auditor", "description": "Read-only audit access"},
]

# ---------------------------------------------------------------------------
# Canonical permissions (module.resource.action)
# ---------------------------------------------------------------------------
SEED_PERMISSIONS = [
    # Identity
    ("identity.user.view", "identity", "user", "view"),
    ("identity.user.create", "identity", "user", "create"),
    ("identity.user.edit", "identity", "user", "edit"),
    ("identity.role.view", "identity", "role", "view"),
    ("identity.role.create", "identity", "role", "create"),
    ("identity.role.edit", "identity", "role", "edit"),
    ("identity.permission.view", "identity", "permission", "view"),
    # Products / master data
    ("products.category.view", "products", "category", "view"),
    ("products.category.create", "products", "category", "create"),
    ("products.category.edit", "products", "category", "edit"),
    ("products.product.view", "products", "product", "view"),
    ("products.product.create", "products", "product", "create"),
    ("products.product.edit", "products", "product", "edit"),
    ("products.warehouse.view", "products", "warehouse", "view"),
    ("products.warehouse.create", "products", "warehouse", "create"),
    # Sales
    ("sales.quotation.view", "sales", "quotation", "view"),
    ("sales.quotation.create", "sales", "quotation", "create"),
    ("sales.quotation.edit", "sales", "quotation", "edit"),
    ("sales.invoice.view", "sales", "invoice", "view"),
    ("sales.invoice.create", "sales", "invoice", "create"),
    ("sales.invoice.post", "sales", "invoice", "post"),
    ("sales.invoice.reverse", "sales", "invoice", "reverse"),
    # Payments
    ("payments.payment.view", "payments", "payment", "view"),
    ("payments.payment.create", "payments", "payment", "create"),
    ("payments.payment.allocate", "payments", "payment", "allocate"),
    ("payments.payment.reverse", "payments", "payment", "reverse"),
    # Credit
    ("credit.release.view", "credit", "release", "view"),
    ("credit.release.approve", "credit", "release", "approve"),
    ("credit.release.reject", "credit", "release", "reject"),
    # Inventory
    ("inventory.stock.view", "inventory", "stock", "view"),
    ("inventory.delivery.release", "inventory", "delivery", "release"),
    ("inventory.transfer.create", "inventory", "transfer", "create"),
    ("inventory.adjustment.approve", "inventory", "adjustment", "approve"),
    # Procurement
    ("procurement.rfq.view", "procurement", "rfq", "view"),
    ("procurement.rfq.create", "procurement", "rfq", "create"),
    ("procurement.po.view", "procurement", "po", "view"),
    ("procurement.po.create", "procurement", "po", "create"),
    ("procurement.po.approve", "procurement", "po", "approve"),
    ("procurement.goods_receipt.create", "procurement", "goods_receipt", "create"),
    # Accounting
    ("accounting.journal.view", "accounting", "journal", "view"),
    ("accounting.journal.post", "accounting", "journal", "post"),
    ("accounting.journal.reverse", "accounting", "journal", "reverse"),
    ("accounting.reports.view", "accounting", "reports", "view"),
    # HR
    ("hr.employee.view", "hr", "employee", "view"),
    ("hr.employee.create", "hr", "employee", "create"),
    ("hr.payroll.run", "hr", "payroll", "run"),
    ("hr.payroll.approve", "hr", "payroll", "approve"),
    # Assets
    ("assets.asset.view", "assets", "asset", "view"),
    ("assets.asset.create", "assets", "asset", "create"),
    ("assets.maintenance.view", "assets", "maintenance", "view"),
    # Audit
    ("audit.log.view", "audit", "log", "view"),
]


async def seed_identity(session: AsyncSession) -> None:
    """Seed roles and permissions. Idempotent."""
    perm_repo = PermissionRepository(session)
    role_repo = RoleRepository(session)

    # Seed permissions
    for code, module, resource, action in SEED_PERMISSIONS:
        perm = Permission(code=code, module=module, resource=resource, action=action)
        await perm_repo.upsert(perm)

    # Seed roles
    for r in SEED_ROLES:
        if not await role_repo.get_by_code(r["code"]):
            role = Role(code=r["code"], name=r["name"], description=r.get("description"))
            session.add(role)

    await session.flush()
