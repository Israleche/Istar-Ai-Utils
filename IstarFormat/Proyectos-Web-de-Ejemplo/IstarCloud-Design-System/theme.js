"use strict";

const themeButton = document.querySelector("#theme-toggle");
const themeLabel = document.querySelector("#theme-label");
const root = document.documentElement;
const storageKey = "istar-format-web-theme";

function setTheme(theme, persist = true) {
    const isLight = theme === "light";
    root.classList.toggle("light", isLight);
    themeButton.setAttribute("aria-pressed", String(isLight));
    themeButton.setAttribute(
        "aria-label",
        isLight ? "Switch to dark theme" : "Switch to light theme",
    );
    themeLabel.textContent = isLight ? "Dark theme" : "Light theme";

    if (persist) {
        try {
            localStorage.setItem(storageKey, isLight ? "light" : "dark");
        } catch (error) {
            console.warn("Theme preference could not be saved.", error);
        }
    }
}

let savedTheme = "dark";
try {
    savedTheme = localStorage.getItem(storageKey) || "dark";
} catch (error) {
    console.warn("Theme preference could not be loaded.", error);
}
setTheme(savedTheme, false);

themeButton.addEventListener("click", () => {
    setTheme(root.classList.contains("light") ? "dark" : "light");
});
