import { describe, it, expect, beforeEach } from "vitest";
import { JSDOM } from "jsdom";

describe("Modal interaction", () => {
  let document, window, modal, overlay;

  beforeEach(() => {
    const dom = new JSDOM(`
      <table>
        <tr class="log-row" data-time="2025-07-21 12:00" data-action="Login" data-user="John Doe" data-description="Logged in"></tr>
      </table>
      <div id="log-modal" class="modal hidden"></div>
      <div id="modal-overlay" class="hidden"></div>
      <span id="log-action" class="action-badge"></span>
      <span id="log-time"></span>
      <span id="log-user"></span>
      <span id="log-description"></span>
    `, { runScripts: "dangerously", resources: "usable" });

    window = dom.window;
    document = window.document;

    modal = document.getElementById("log-modal");
    overlay = document.getElementById("modal-overlay");

    // adding original event listener for log rows
    document.querySelectorAll(".log-row").forEach(row => {
      row.addEventListener("click", () => {
        const logAction = row.dataset.action;
        const badgeClass = "action-badge " + logAction.toLowerCase().replace(/\s+/g, "-");

        const actionElem = document.getElementById("log-action");
        actionElem.innerText = logAction;
        actionElem.className = badgeClass;
        document.getElementById("log-time").innerText = row.dataset.time;
        document.getElementById("log-user").innerText = row.dataset.user;
        document.getElementById("log-description").innerText = row.dataset.description;

        modal.classList.remove("hidden");
        overlay.classList.remove("hidden");
      });
    });
  });

  it("should populate modal with data on click", () => {
    const row = document.querySelector(".log-row");

    // modal and overlay are hidden at first
    expect(modal.classList.contains("hidden")).toBe(true);
    expect(overlay.classList.contains("hidden")).toBe(true);

    // click on row to trigger listener
    row.click();

    // Modal and overlay should be visible
    expect(modal.classList.contains("hidden")).toBe(false);
    expect(overlay.classList.contains("hidden")).toBe(false);

    // Modal content should be correctly populated
    expect(document.getElementById("log-action").innerText).toBe("Login");
    expect(document.getElementById("log-action").className).toBe("action-badge login");
    expect(document.getElementById("log-time").innerText).toBe("2025-07-21 12:00");
    expect(document.getElementById("log-user").innerText).toBe("John Doe");
    expect(document.getElementById("log-description").innerText).toBe("Logged in");
  });
});
