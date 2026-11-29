(() => {
  const header = document.querySelector(".ui-masthead");
  if (!header) return;
  const menus = header.querySelectorAll("details");
  const desktop = window.matchMedia("(min-width: 50rem) and (hover: hover)");
  for (const menu of header.querySelectorAll(".ui-submenu")) {
    const item = menu.closest("li");
    item.querySelector("a").addEventListener("pointerenter", () => {
      if (desktop.matches) menu.open = true;
    });
    item.addEventListener("pointerleave", () => {
      if (!menu.contains(document.activeElement)) menu.open = false;
    });
  }
  function closeOutside(event) {
    for (const menu of menus) {
      const group = menu.closest(".ui-nav-item") || menu;
      if (menu.open && !group.contains(event.target)) menu.open = false;
    }
  }
  document.addEventListener("click", closeOutside);
  document.addEventListener("focusin", closeOutside);
  header.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    for (const menu of menus) {
      if (!menu.open) continue;
      menu.open = false;
      menu.querySelector("summary").focus();
    }
  });
})();
