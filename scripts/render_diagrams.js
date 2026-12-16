// Draws Mermaid sources to SVG files. Called by generate_diagrams.py, which
// sends a JSON list of {source, stamp, out} on stdin.
// Needs the `playwright` package and an installed Google Chrome.
const fs = require("fs");
const { chromium } = require("playwright");

const MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js";

async function main() {
  const jobs = JSON.parse(fs.readFileSync(0, "utf8"));
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const page = await browser.newPage();
    await page.setContent("<!doctype html><body></body>");
    await page.addScriptTag({ url: MERMAID_URL });
    await page.evaluate(() =>
      window.mermaid.initialize({
        startOnLoad: false,
        theme: "neutral",
        // Plain SVG text: HTML labels get clipped when the SVG is shown as an image.
        htmlLabels: false,
        flowchart: { htmlLabels: false },
        fontFamily: "Helvetica, Arial, sans-serif",
      })
    );
    for (const [index, job] of jobs.entries()) {
      const source = job.source.replace(/<\/?small>/g, "");
      const svg = await page.evaluate(
        async ({ source, id }) => {
          const { svg } = await window.mermaid.render(id, source);
          const holder = document.createElement("div");
          holder.innerHTML = svg;
          const el = holder.querySelector("svg");
          const [x, y, w, h] = el.getAttribute("viewBox").split(/\s+/).map(Number);
          el.setAttribute("width", Math.ceil(w));
          el.setAttribute("height", Math.ceil(h));
          el.removeAttribute("style");
          // White card, so it reads on both GitHub themes.
          const card = document.createElementNS("http://www.w3.org/2000/svg", "rect");
          Object.entries({ x, y, width: w, height: h, rx: 8, fill: "#ffffff" }).forEach(
            ([k, v]) => card.setAttribute(k, v)
          );
          el.insertBefore(card, el.firstChild);
          return new XMLSerializer().serializeToString(el);
        },
        { source, id: `d${index}` }
      );
      // SVG text shows Mermaid's label entities literally, so undo the double escaping.
      const clean = svg.replace(/&amp;(amp|quot|lt|gt);/g, "&$1;");
      fs.writeFileSync(job.out, `${clean}\n${job.stamp}\n`);
    }
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
