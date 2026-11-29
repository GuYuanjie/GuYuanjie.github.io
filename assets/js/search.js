(() => {
  const dialog = document.getElementById("search-wrapper");
  const input = document.getElementById("search-query");
  const results = document.getElementById("search-results");
  const status = dialog.querySelector(".ui-search-status");
  const trigger = document.getElementById("search-button");
  const resourceLabels = { paper: "Paper", code: "Code", data: "Data" };
  let index;
  let papersByDOI;
  let resourceCommands;
  let loading;
  let opener;
  let backdropPress = false;

  function textElement(tag, className, text) {
    const element = document.createElement(tag);
    element.className = className;
    element.textContent = text;
    return element;
  }
  function findMatches(term) {
    const normalized = term.replace(/^(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)/i, "").toLowerCase();
    const paper = papersByDOI.get(normalized);
    if (paper) return [paper];
    const resource = resourceCommands.get(normalized);
    if (resource) return [resource];
    const matches = index.search(term).map(match => match.item);
    // Lead with the experiment when its acronym also occurs on several pages.
    const project = matches.find(item => item.type === "project" && item.title.toLowerCase() === normalized);
    return project ? [project, ...matches.filter(item => item !== project)] : matches;
  }
  function resultRow(item) {
    const row = document.createElement("li");
    const link = document.createElement("a");
    link.className = "ui-result-main";
    link.href = item.externalUrl || item.permalink;
    if (item.externalUrl) {
      link.target = "_blank";
      link.rel = "noopener";
    }
    link.append(textElement("strong", "ui-result-title", item.title));
    let meta = ["Page"];
    if (item.type === "paper") meta = ["Publication", item.venue, item.year];
    if (item.type === "project") meta = ["Project", item.section];
    if (item.type === "resource") meta = [item.section];
    link.append(textElement("span", "ui-result-meta", meta.filter(Boolean).join(" · ")));
    if (item.summary && item.summary !== item.title) link.append(textElement("span", "ui-result-summary", item.summary));
    row.append(link);
    if (item.paper) {
      const actions = document.createElement("div");
      actions.className = "ui-result-actions";
      for (const [key, label] of Object.entries(resourceLabels)) {
        if (!item[key]) continue;
        const action = textElement("a", "ui-result-action", label);
        action.href = item[key];
        action.setAttribute("aria-label", label + " for " + item.title);
        actions.append(action);
      }
      row.append(actions);
    }
    return row;
  }
  function updateResults() {
    const term = input.value.trim();
    const matches = term && index ? findMatches(term) : [];
    results.replaceChildren(...matches.map(resultRow));
    status.textContent = term && index && !matches.length ? "No results." : "";
  }
  async function loadIndex() {
    if (index || loading) return;
    loading = true;
    try {
      const response = await fetch(dialog.dataset.url + "index.json");
      if (!response.ok) throw new Error("Search index unavailable");
      const entries = await response.json();
      papersByDOI = new Map(entries.filter(item => item.doi).map(item => [item.doi.toLowerCase(), item]));
      resourceCommands = new Map();
      for (const project of entries.filter(item => item.type === "project")) {
        for (const [key, label] of Object.entries(resourceLabels)) {
          if (!project[key]) continue;
          const name = project.title.toLowerCase();
          const resource = { type: "resource", title: project.title + " · " + label, permalink: project[key], section: project.section };
          resourceCommands.set(name + " " + key, resource);
          resourceCommands.set(key + " " + name, resource);
        }
      }
      index = new Fuse(entries, {
        shouldSort: true, ignoreLocation: true, threshold: .17,
        keys: [{ name: "title", weight: 4 }, { name: "alias", weight: 3 }, "doi", "keywords", "authors",
               "section", "venue", "year", "summary", { name: "content", weight: .35 }]
      });
      updateResults();
    } catch {
      status.textContent = "Search could not load.";
    } finally {
      loading = false;
    }
  }
  function showSearch(origin) {
    if (dialog.open) return;
    opener = origin || trigger;
    dialog.showModal();
    input.focus();
    loadIndex();
  }
  trigger?.addEventListener("click", () => showSearch(trigger));
  document.getElementById("close-search-button").addEventListener("click", () => dialog.close());
  dialog.addEventListener("pointerdown", event => {
    backdropPress = event.target === dialog;
  });
  dialog.addEventListener("click", event => {
    if (backdropPress && event.target === dialog) dialog.close();
    backdropPress = false;
  });
  dialog.addEventListener("close", () => {
    input.value = "";
    updateResults();
    opener?.focus();
  });
  results.addEventListener("click", event => {
    if (event.target.closest("a")) {
      opener = null;
      dialog.close();
    }
  });
  input.addEventListener("input", () => {
    updateResults();
    if (!index) loadIndex();
  });
  document.addEventListener("keydown", event => {
    if (event.key === "/" && !dialog.open && !event.ctrlKey && !event.altKey && !event.metaKey &&
        !event.target.closest("input, textarea, select, [contenteditable=true]")) {
      event.preventDefault();
      showSearch(document.activeElement === document.body ? trigger : document.activeElement);
    }
  });
  dialog.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      event.preventDefault();
      dialog.close();
      return;
    }
    const links = Array.from(results.querySelectorAll(".ui-result-main"));
    if (!links.length) return;
    const current = links.indexOf(document.activeElement.closest("li")?.querySelector(".ui-result-main"));
    if (event.key === "ArrowDown") {
      event.preventDefault();
      links[Math.min(current + 1, links.length - 1)].focus();
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      (current > 0 ? links[current - 1] : input).focus();
    } else if (event.key === "Enter" && event.target === input) {
      event.preventDefault();
      links[0].click();
    }
  });
})();
