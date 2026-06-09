(function () {
  let popup = null;

  function showTooltip(text, x, y) {
    if (!popup) {
      popup = document.createElement("div");
      popup.className = "tooltip-popup";
      document.body.appendChild(popup);
    }
    popup.textContent = text;
    popup.style.left = Math.min(x + 12, window.innerWidth - 300) + "px";
    popup.style.top = y + 12 + "px";
    popup.style.display = "block";
  }

  function hideTooltip() {
    if (popup) popup.style.display = "none";
  }

  document.querySelectorAll("[data-tooltip]").forEach((el) => {
    el.addEventListener("mouseenter", (e) => showTooltip(el.dataset.tooltip, e.clientX, e.clientY));
    el.addEventListener("mousemove", (e) => showTooltip(el.dataset.tooltip, e.clientX, e.clientY));
    el.addEventListener("mouseleave", hideTooltip);
  });

  document.querySelectorAll(".case-soon").forEach((el) => {
    const tips = Array.from(el.attributes)
      .filter((a) => a.name.startsWith("data-stretch"))
      .map((a) => a.value)
      .join("\n\n");
    if (tips) {
      el.addEventListener("mouseenter", (e) => showTooltip(tips, e.clientX, e.clientY));
      el.addEventListener("mousemove", (e) => showTooltip(tips, e.clientX, e.clientY));
      el.addEventListener("mouseleave", hideTooltip);
    }
  });
})();
