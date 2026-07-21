/**
 * Unit tests for auth helpers (tokenStore, types shape).
 * Browser-environment APIs are mocked via jsdom (vitest.config.ts env: jsdom).
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { tokenStore } from "../../lib/auth/token";
import type { MeResponse, TokenResponse } from "../../lib/auth/types";

// ---------------------------------------------------------------------------
// tokenStore
// ---------------------------------------------------------------------------
describe("tokenStore", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  it("returns null when no token is stored", () => {
    expect(tokenStore.getAccess()).toBeNull();
    expect(tokenStore.getRefresh()).toBeNull();
  });

  it("stores and retrieves tokens", () => {
    tokenStore.set("acc_123", "ref_456");
    expect(tokenStore.getAccess()).toBe("acc_123");
    expect(tokenStore.getRefresh()).toBe("ref_456");
  });

  it("clears tokens", () => {
    tokenStore.set("acc_123", "ref_456");
    tokenStore.clear();
    expect(tokenStore.getAccess()).toBeNull();
    expect(tokenStore.getRefresh()).toBeNull();
  });

  it("overwrites existing tokens on set", () => {
    tokenStore.set("old_acc", "old_ref");
    tokenStore.set("new_acc", "new_ref");
    expect(tokenStore.getAccess()).toBe("new_acc");
    expect(tokenStore.getRefresh()).toBe("new_ref");
  });
});

// ---------------------------------------------------------------------------
// Type shape assertions (compile-time + runtime)
// ---------------------------------------------------------------------------
describe("TokenResponse shape", () => {
  it("has the expected fields", () => {
    const tr: TokenResponse = {
      access_token: "tok",
      refresh_token: "ref",
      token_type: "bearer",
      user: {
        id: "uuid",
        email: "a@b.com",
        username: null,
        user_type: "EMPLOYEE",
        status: "ACTIVE",
        last_login_at: null,
        created_at: "2024-01-01T00:00:00Z",
        updated_at: "2024-01-01T00:00:00Z",
      },
    };
    expect(tr.token_type).toBe("bearer");
    expect(tr.user.email).toBe("a@b.com");
  });
});

describe("MeResponse shape", () => {
  it("has roles and permissions arrays", () => {
    const me: MeResponse = {
      id: "uuid",
      email: "a@b.com",
      username: "alice",
      user_type: "EMPLOYEE",
      status: "ACTIVE",
      roles: ["ACCOUNTANT"],
      permissions: ["accounting.journal.view"],
    };
    expect(me.roles).toContain("ACCOUNTANT");
    expect(me.permissions).toContain("accounting.journal.view");
  });
});

// ---------------------------------------------------------------------------
// Dashboard visibility logic (extracted pure function)
// ---------------------------------------------------------------------------
describe("module card visibility", () => {
  type Card = { roles: string[]; permissions: string[] };

  function isVisible(card: Card, roles: string[], perms: string[]): boolean {
    if (card.roles.length === 0 && card.permissions.length === 0) return true;
    const roleMatch = card.roles.some((r) => roles.includes(r));
    const permMatch =
      card.permissions.length === 0 ||
      card.permissions.some((p) => perms.includes(p));
    return roleMatch && permMatch;
  }

  it("shows card when role matches and permission matches", () => {
    const card = { roles: ["ACCOUNTANT"], permissions: ["accounting.journal.view"] };
    expect(isVisible(card, ["ACCOUNTANT"], ["accounting.journal.view"])).toBe(true);
  });

  it("hides card when role does not match", () => {
    const card = { roles: ["ACCOUNTANT"], permissions: ["accounting.journal.view"] };
    expect(isVisible(card, ["STORE_MAN"], ["accounting.journal.view"])).toBe(false);
  });

  it("hides card when permission missing and role matches", () => {
    const card = { roles: ["ACCOUNTANT"], permissions: ["accounting.journal.view"] };
    expect(isVisible(card, ["ACCOUNTANT"], [])).toBe(false);
  });

  it("shows card with no restrictions to any user", () => {
    const card = { roles: [], permissions: [] };
    expect(isVisible(card, [], [])).toBe(true);
  });

  it("shows card when user is SYSTEM_ADMIN", () => {
    const card = { roles: ["SYSTEM_ADMIN"], permissions: ["identity.user.view"] };
    expect(isVisible(card, ["SYSTEM_ADMIN"], ["identity.user.view"])).toBe(true);
  });
});
