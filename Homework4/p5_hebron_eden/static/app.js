// Comment board enhancements. Everything here is optional: without
// JavaScript the forms still post normally and the page reloads.
"use strict";

// ---- live character counter for the comment box
function setupCounter() {
  const box = document.getElementById("comment");
  const counter = document.getElementById("counter");
  if (!box || !counter) return;
  const max = Number(box.getAttribute("maxlength"));
  const update = () => {
    const n = box.value.length;
    counter.textContent = `${n} / ${max}`;
    counter.classList.toggle("near", n >= max * 0.9 && n < max);
    counter.classList.toggle("full", n >= max);
  };
  box.addEventListener("input", update);
  update();
}

// ---- show a flash message without reloading
function showFlash(message, category) {
  const area = document.getElementById("flashes");
  area.innerHTML = "";
  const p = document.createElement("p");
  p.className = `flash ${category}`;
  p.textContent = message;
  area.appendChild(p);
}

// ---- post a comment with fetch() instead of a full page reload
function setupAjaxPost() {
  const form = document.getElementById("comment-form");
  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button[type=submit]");
    button.disabled = true;
    try {
      const response = await fetch(form.dataset.api, {
        method: "POST",
        body: new FormData(form),
      });
      const data = await response.json();
      if (!data.ok) {
        showFlash(data.error, "error");
        return;
      }
      showFlash(data.message, "success");
      form.reset();
      form.querySelector("#comment").dispatchEvent(new Event("input"));
      if (form.dataset.page !== "1") {   // new comments appear on page 1
        window.location.href = window.location.pathname;
        return;
      }
      const table = document.querySelector("table.comments");
      table.hidden = false;
      document.querySelector("p.empty")?.remove();
      table.tBodies[0].insertAdjacentHTML("afterbegin", data.row);
      table.tBodies[0].rows[0].classList.add("new");
    } catch (err) {
      form.submit();                     // fall back to a normal post
    } finally {
      button.disabled = false;
    }
  });
}

// ---- keep "5 min ago" timestamps fresh while the page is open
function relativeTime(date) {
  const secs = (Date.now() - date.getTime()) / 1000;
  if (secs < 60) return "just now";
  if (secs < 3600) return `${Math.floor(secs / 60)} min ago`;
  if (secs < 86400) {
    const h = Math.floor(secs / 3600);
    return `${h} hour${h > 1 ? "s" : ""} ago`;
  }
  return null;  // older: keep the date the server printed
}

function refreshTimes() {
  document.querySelectorAll("time[datetime]").forEach((el) => {
    const text = relativeTime(new Date(el.getAttribute("datetime")));
    if (text) el.textContent = text;
  });
}

// ---- theme toggle: Auto (follow the system) -> Light -> Dark -> Auto
const THEMES = {
  auto:  { icon: "\u25D0", label: "Auto",  next: "light" },
  light: { icon: "\u2600", label: "Light", next: "dark" },
  dark:  { icon: "\u263E", label: "Dark",  next: "auto" },
};

function currentTheme() {
  return document.documentElement.dataset.theme || "auto";
}

function applyTheme(theme) {
  const root = document.documentElement;
  if (theme === "auto") delete root.dataset.theme;
  else root.dataset.theme = theme;
  try {
    if (theme === "auto") localStorage.removeItem("theme");
    else localStorage.setItem("theme", theme);
  } catch (e) { /* storage blocked: the theme lasts for this page only */ }
  const button = document.getElementById("theme-toggle");
  button.querySelector(".icon").textContent = THEMES[theme].icon;
  button.querySelector(".label").textContent = THEMES[theme].label;
  button.setAttribute("aria-label", `Theme: ${THEMES[theme].label}. Switch to ${THEMES[THEMES[theme].next].label}.`);
}

function setupThemeToggle() {
  const button = document.getElementById("theme-toggle");
  if (!button) return;
  button.hidden = false;          // only useful with JavaScript on
  applyTheme(currentTheme());
  button.addEventListener("click", () => applyTheme(THEMES[currentTheme()].next));
}

document.addEventListener("DOMContentLoaded", () => {
  setupThemeToggle();
  setupCounter();
  setupAjaxPost();
  setInterval(refreshTimes, 30000);
});
