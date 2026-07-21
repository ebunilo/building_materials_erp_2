"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useAuth } from "../../lib/auth";

// ---------------------------------------------------------------------------
// Module cards — visibility driven by role/permission
// ---------------------------------------------------------------------------

interface ModuleCard {
  title: string;
  description: string;
  href: string;
  /** At least one of these role codes grants visibility. Empty = visible to all. */
  roles: string[];
  /** At least one of these permission codes grants visibility. Empty = roles only. */
  permissions: string[];
}

const MODULE_CARDS: ModuleCard[] = [
  {
    title: "Sales & Quotations",
    description: "Manage customer quotations and invoices",
    href: "/sales",
    roles: ["SYSTEM_ADMIN", "SALES_OFFICER", "CUSTOMER_CARE", "MANAGEMENT"],
    permissions: ["sales.quotation.view"],
  },
  {
    title: "Payments",
    description: "Record and allocate customer payments",
    href: "/payments",
    roles: ["SYSTEM_ADMIN", "ACCOUNTANT", "FINANCE_MANAGER", "MANAGEMENT"],
    permissions: ["payments.payment.view"],
  },
  {
    title: "Inventory",
    description: "View stock levels and manage movements",
    href: "/inventory",
    roles: ["SYSTEM_ADMIN", "STORE_MAN", "MANAGEMENT"],
    permissions: ["inventory.stock.view"],
  },
  {
    title: "Procurement",
    description: "RFQs, purchase orders and goods receipt",
    href: "/procurement",
    roles: ["SYSTEM_ADMIN", "PURCHASE_MANAGER", "MANAGEMENT"],
    permissions: ["procurement.po.view"],
  },
  {
    title: "Accounting",
    description: "Journals, reconciliation and financial reports",
    href: "/accounting",
    roles: ["SYSTEM_ADMIN", "ACCOUNTANT", "FINANCE_MANAGER", "MANAGEMENT"],
    permissions: ["accounting.journal.view"],
  },
  {
    title: "HR & Payroll",
    description: "Employees, payroll runs and daily workers",
    href: "/hr",
    roles: ["SYSTEM_ADMIN", "HR_OFFICER", "PAYROLL_OFFICER", "MANAGEMENT"],
    permissions: ["hr.employee.view"],
  },
  {
    title: "Fleet & Transport",
    description: "Vehicles, drivers, trips and fuel",
    href: "/fleet",
    roles: ["SYSTEM_ADMIN", "TRANSPORT_MANAGER", "MANAGEMENT"],
    permissions: [],
  },
  {
    title: "Assets",
    description: "Company assets and maintenance schedules",
    href: "/assets",
    roles: ["SYSTEM_ADMIN", "ASSET_MANAGER", "MANAGEMENT"],
    permissions: ["assets.asset.view"],
  },
  {
    title: "Audit Log",
    description: "Review all critical system events",
    href: "/audit",
    roles: ["SYSTEM_ADMIN", "AUDITOR", "MANAGEMENT"],
    permissions: ["audit.log.view"],
  },
  {
    title: "Identity & Access",
    description: "Users, roles and permission management",
    href: "/identity",
    roles: ["SYSTEM_ADMIN"],
    permissions: ["identity.user.view"],
  },
];

function isCardVisible(card: ModuleCard, roles: string[], permissions: string[]): boolean {
  if (card.roles.length === 0 && card.permissions.length === 0) return true;
  const roleMatch = card.roles.some((r) => roles.includes(r));
  const permMatch = card.permissions.length === 0 || card.permissions.some((p) => permissions.includes(p));
  return roleMatch && permMatch;
}

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------
export default function DashboardPage() {
  const { user, isAuthenticated, isLoading, logout } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.replace("/login");
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading || !user) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <span className="text-gray-500 text-sm">Loading…</span>
      </div>
    );
  }

  const visibleCards = MODULE_CARDS.filter((card) =>
    isCardVisible(card, user.roles, user.permissions)
  );

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Top navigation bar */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <span className="text-lg font-semibold text-gray-900">
            Iron &amp; Building Materials ERP
          </span>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">
              {user.email}
              {user.roles.length > 0 && (
                <span className="ml-2 text-xs text-gray-400">
                  ({user.roles.join(", ")})
                </span>
              )}
            </span>
            <button
              onClick={logout}
              className="text-sm text-red-600 hover:text-red-800 font-medium"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <h2 className="text-xl font-semibold text-gray-800 mb-6">Dashboard</h2>

        {visibleCards.length === 0 ? (
          <p className="text-gray-500 text-sm">
            You don&apos;t have access to any modules. Contact your system administrator.
          </p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {visibleCards.map((card) => (
              <a
                key={card.href}
                href={card.href}
                className="block bg-white rounded-lg border border-gray-200 p-6 hover:border-blue-400 hover:shadow-sm transition-all"
              >
                <h3 className="text-base font-semibold text-gray-900">
                  {card.title}
                </h3>
                <p className="mt-1 text-sm text-gray-500">{card.description}</p>
              </a>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
