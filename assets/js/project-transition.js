(() => {
  if (!("onpageswap" in window && "onpagereveal" in window)) return;
  function pair(transition, otherURL) {
    if (!transition) return;
    let title;
    if (otherURL && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const other = new URL(otherURL);
      const home = new URL(document.querySelector(".ui-brand").href);
      if (other.origin === home.origin && other.pathname === home.pathname) {
        title = [...document.querySelectorAll("[data-project-heading]")].find(
          node => node.dataset.projectHeading === location.hash.slice(1)
        );
      } else {
        const card = [...document.querySelectorAll("a.paper-card")].find(link => link.href === other.href);
        title = card?.querySelector("[data-project-title]");
      }
    }
    if (!title) {
      transition.skipTransition();
      return;
    }
    const root = document.documentElement;
    root.classList.add("project-transition");
    title.style.viewTransitionName = "research-project-title";
    const clear = () => {
      title.style.removeProperty("view-transition-name");
      root.classList.remove("project-transition");
    };
    transition.finished.then(clear, clear);
  }
  addEventListener("pageswap", event => pair(event.viewTransition, event.activation?.entry?.url));
  addEventListener("pagereveal", event => pair(event.viewTransition, window.navigation?.activation?.from?.url || document.referrer));
})();
