document.addEventListener("DOMContentLoaded", function () {
  var alerts = document.querySelectorAll(".ub-auto-dismiss");
  alerts.forEach(function (el) {
    setTimeout(function () {
      el.classList.add("fade");
      setTimeout(function () {
        el.remove();
      }, 250);
    }, 5000);
  });

  var htmlEl = document.documentElement;
  var toggleBtn = document.getElementById("ubThemeToggle");
  var themeLabel = document.getElementById("ubThemeLabel");

  function applyTheme(theme) {
    var mode = theme === "dark" ? "dark" : "light";
    htmlEl.setAttribute("data-bs-theme", mode);
    try {
      localStorage.setItem("ub-theme", mode);
    } catch (e) {}
    if (themeLabel) {
      themeLabel.textContent = mode === "dark" ? "Light" : "Dark";
    }
  }

  var initialTheme = htmlEl.getAttribute("data-bs-theme") || "light";
  applyTheme(initialTheme);

  if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
      var current = htmlEl.getAttribute("data-bs-theme") || "light";
      applyTheme(current === "dark" ? "light" : "dark");
    });
  }
});