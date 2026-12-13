// Keep controls outside the source so selection and copying never include UI labels.
(() => {
  const guide = document.querySelector("main.guide");
  if (!guide) return;

  const status = document.createElement("span");
  status.className = "copy-status";
  status.setAttribute("role", "status");
  guide.append(status);

  const sources = guide.querySelectorAll("pre > code, #test-the-connection ~ blockquote:first-of-type");
  sources.forEach((source, i) => {
    const prompt = source.tagName === "BLOCKQUOTE";
    const block = prompt ? source : source.parentElement;
    if (block.closest(".copy-block")) return;
    const frame = document.createElement("div");
    frame.className = "copy-block";
    const button = document.createElement("button");
    button.type = "button";
    button.className = "guide-copy";
    const label = prompt ? "Copy test prompt" : "Copy code";
    button.setAttribute("aria-label", prompt ? label : label + " block " + (i + 1));
    button.title = label;
    button.innerHTML = `<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><g><rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2"/></g><path class="copy-tick" d="m5 12 4 4L19 6"/></svg>`;
    block.before(frame);
    frame.append(block, button);
    let timer;
    button.addEventListener("click", async () => {
      clearTimeout(timer);
      status.textContent = "";
      try {
        await navigator.clipboard.writeText(source.textContent.trimEnd());
        button.dataset.state = "copied";
        button.title = status.textContent = "Copied";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(source);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        button.dataset.state = "selected";
        button.title = status.textContent = "Selected. Use your device’s Copy command.";
      }
      clearTimeout(timer);
      timer = setTimeout(() => {
        delete button.dataset.state;
        button.title = label;
      }, 2200);
    });
  });
})();
