import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { handleFormSubmit } from "./main.js";

describe("handleFormSubmit", () => {
    let form;

    beforeEach(() => {
        document.body.innerHTML = `
      <form action="/login">
        <input name="username" value="testuser" />
        <button type="submit">Submit</button>
      </form>
    `;
        form = document.querySelector("form");
        vi.resetAllMocks();
    });

    afterEach(() => {
    // Clear any error divs that might have been added
        const errorDiv = form.querySelector(".mb-4");
        if (errorDiv) errorDiv.remove();
    });

    it("redirects to URL if response is ok and data.redirect present", async () => {
        const mockJson = { redirect: "/dashboard" };
        global.fetch = vi.fn(() =>
            Promise.resolve({
                ok: true,
                json: () => Promise.resolve(mockJson),
            })
        );

        // Mock window.location.href setter
        delete window.location;
        window.location = { href: "" };

        await handleFormSubmit(form, "/login");

        expect(fetch).toHaveBeenCalledWith("/login", expect.objectContaining({
            method: "POST",
            body: expect.any(FormData),
            headers: { "X-Requested-With": "XMLHttpRequest" },
        }));

        expect(window.location.href).toBe("/dashboard");
    });

    it("inserts error message div on non-ok response", async () => {
        const mockJson = { message: "Invalid credentials" };
        global.fetch = vi.fn(() =>
            Promise.resolve({
                ok: false,
                json: () => Promise.resolve(mockJson),
            })
        );

        await handleFormSubmit(form, "/login");

        const errorDiv = form.querySelector(".mb-4");
        expect(errorDiv).not.toBeNull();
        expect(errorDiv.textContent).toBe("Invalid credentials");
    });

    it("inserts generic error message if none provided", async () => {
        global.fetch = vi.fn(() =>
            Promise.resolve({
                ok: false,
                json: () => Promise.resolve({}),
            })
        );

        await handleFormSubmit(form, "/login");

        const errorDiv = form.querySelector(".mb-4");
        expect(errorDiv.textContent).toBe("An error occurred");
    });

    it("catches and logs fetch errors", async () => {
        const consoleErrorSpy = vi.spyOn(console, "error").mockImplementation(() => {});

        global.fetch = vi.fn(() => Promise.reject(new Error("Network error")));

        await handleFormSubmit(form, "/login");

        expect(consoleErrorSpy).toHaveBeenCalledWith("Error:", expect.any(Error));

        consoleErrorSpy.mockRestore();
    });
});
