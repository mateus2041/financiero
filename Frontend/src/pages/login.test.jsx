import React, { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import Login from "./login";

vi.mock("react-router-dom", () => ({
  useNavigate: () => vi.fn(),
}));

describe("administrator login attempt limit", () => {
  let container;
  let root;
  let originalFetch;

  beforeEach(() => {
    globalThis.IS_REACT_ACT_ENVIRONMENT = true;
    vi.useFakeTimers();
    originalFetch = global.fetch;
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 401,
      json: async () => ({ detail: "Código de administrador inválido" }),
    });
    container = document.createElement("div");
    document.body.appendChild(container);
    root = createRoot(container);
    act(() => {
      root.render(<Login />);
    });
  });

  afterEach(() => {
    act(() => root.unmount());
    container.remove();
    global.fetch = originalFetch;
    vi.useRealTimers();
    delete globalThis.IS_REACT_ACT_ENVIRONMENT;
  });

  const setFieldValue = (field, value) => {
    const setter = Object.getOwnPropertyDescriptor(
      Object.getPrototypeOf(field),
      "value"
    ).set;
    setter.call(field, value);
    field.dispatchEvent(
      new Event(field.tagName === "SELECT" ? "change" : "input", {
        bubbles: true,
      })
    );
  };

  test("blocks after three failures and unlocks after thirty seconds", async () => {
    act(() => {
      setFieldValue(container.querySelector("#rol"), "administrador");
      setFieldValue(
        container.querySelector("#documento-administrador"),
        "1234567890"
      );
      setFieldValue(
        container.querySelector("#codigo-administrador"),
        "incorrecto"
      );
    });

    const form = container.querySelector("form");
    for (let attempt = 1; attempt <= 3; attempt += 1) {
      await act(async () => {
        form.dispatchEvent(
          new Event("submit", { bubbles: true, cancelable: true })
        );
        await Promise.resolve();
      });
    }

    expect(global.fetch).toHaveBeenCalledTimes(3);
    expect(container.textContent).toContain("Has agotado los 3 intentos");
    expect(container.querySelector("#codigo-administrador").disabled).toBe(true);

    act(() => {
      vi.advanceTimersByTime(30000);
    });

    expect(container.querySelector("#codigo-administrador").disabled).toBe(false);
  });
});
