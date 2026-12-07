if (window.katex) {
  const macros = JSON.parse(document.getElementById("note-macros").textContent);

  for (const element of document.querySelectorAll("[data-note-math]")) {
    const rendered = document.createElement("span");
    try {
      window.katex.render(element.dataset.noteMath, rendered, {
        displayMode: element.classList.contains("note-display-math"),
        macros: { ...macros },
        throwOnError: true,
        trust: false,
      });
      element.replaceChildren(...rendered.childNodes);
      element.classList.remove("note-math-source");
    } catch (error) {
      if (!(error instanceof window.katex.ParseError)) {
        console.error(error);
      }
    }
  }
}
