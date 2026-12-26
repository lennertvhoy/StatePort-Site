// The linked stylesheet follows the device when scripts or storage are disabled.
(() => {
  const sheet = document.querySelector("link[data-night]");
  const system = matchMedia("(prefers-color-scheme: dark)");
  const key = "lvh-theme";
  let choice;
  let button;
  try { choice = localStorage.getItem(key); } catch {}
  const dark = () => choice === "dark" || (choice !== "light" && system.matches);
  function update() {
    sheet.media = dark() ? "screen" : "not all";
    if (button) button.textContent = dark() ? "Switch to light theme" : "Switch to dark theme";
  }
  update();
  system.addEventListener("change", update);
  addEventListener("storage", event => {
    if (event.key === key || event.key === null) {
      choice = event.newValue;
      update();
    }
  });
  document.addEventListener("DOMContentLoaded", () => {
    const menu = document.querySelector(".lvh-eco-shortcuts");
    if (!menu) return;
    button = document.createElement("button");
    button.type = "button";
    button.addEventListener("click", () => {
      choice = dark() ? "light" : "dark";
      try { localStorage.setItem(key, choice); } catch {}
      update();
    });
    update();
    menu.prepend(button);
  });
})();
