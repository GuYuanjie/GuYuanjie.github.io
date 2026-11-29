(() => {
  for (const figure of document.querySelectorAll(".valid-compare:not([data-interactive])")) {
    const range = figure.querySelector(".valid-swipe");
    const select = figure.querySelector("select");
    const images = [figure.querySelector(".valid-result"), figure.querySelector(".valid-raw")];
    const presets = figure.querySelectorAll("[data-value]");
    const status = figure.querySelector(".valid-status");
    let displayedDepth = select.value;
    let generation = 0;

    function reveal(value) {
      range.value = value;
      figure.style.setProperty("--split", value + "%");
      figure.dataset.view = value === "0" ? "raw" : value === "100" ? "result" : "split";
      range.setAttribute("aria-valuetext", value + "% VALID, " + (100 - Number(value)) + "% raw");
      for (const button of presets) {
        const selected = button.dataset.value === value;
        button.setAttribute("aria-pressed", String(selected));
      }
    }

    range.addEventListener("input", () => reveal(range.value));
    for (const button of presets) button.addEventListener("click", () => reveal(button.dataset.value));

    select.addEventListener("change", async () => {
      const request = ++generation;
      const option = select.selectedOptions[0];
      const depth = option.value;
      const sources = [option.dataset.result, option.dataset.raw];
      status.textContent = "Loading " + depth + " µm…";
      try {
        await Promise.all(sources.map(src => {
          const preload = new Image();
          preload.src = src;
          return preload.decode();
        }));
        if (generation !== request) return;
        images.forEach((image, i) => {
          image.src = sources[i];
          image.alt = (i === 0 ? "VALID-denoised" : "Raw") + " three-photon section at " + depth + " µm depth.";
        });
        displayedDepth = depth;
        status.textContent = "";
      } catch {
        if (generation !== request) return;
        select.value = displayedDepth;
        status.textContent = "Could not load that section. Please try again.";
      }
    });

    figure.dataset.interactive = "";
    for (const element of figure.querySelectorAll("[hidden]")) element.hidden = false;
    reveal(range.value);
  }
})();
