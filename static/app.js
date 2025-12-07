const form = document.getElementById("scrape-form");
const statusDiv = document.getElementById("status");
const metaDiv = document.getElementById("meta");
const sectionsDiv = document.getElementById("sections");
const downloadBtn = document.getElementById("download-json");

let lastResponse = null;

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const url = document.getElementById("url").value.trim();
  if (!url) return;

  statusDiv.textContent = "Scraping...";
  metaDiv.innerHTML = "";
  sectionsDiv.innerHTML = "";
  downloadBtn.style.display = "none";
  lastResponse = null;

  try {
    const res = await fetch("/scrape", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    const data = await res.json();

    if (!res.ok) {
      statusDiv.textContent = "Error: " + (data.detail || "Unknown error");
      return;
    }

    lastResponse = data;
    statusDiv.textContent = "Done.";

    renderResult(data.result);
    downloadBtn.style.display = "inline-block";
  } catch (err) {
    console.error(err);
    statusDiv.textContent = "Request failed: " + err.message;
  }
});

function renderResult(result) {
  // Meta
  metaDiv.innerHTML = `
    <h2>Meta</h2>
    <pre>${JSON.stringify(result.meta, null, 2)}</pre>
    <h3>Interactions</h3>
    <pre>${JSON.stringify(result.interactions, null, 2)}</pre>
    <h3>Errors</h3>
    <pre>${JSON.stringify(result.errors, null, 2)}</pre>
  `;

  // Sections
  const sections = result.sections || [];
  const list = document.createElement("div");
  list.className = "sections-list";

  sections.forEach((sec, i) => {
    const wrapper = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = `${i + 1}. ${sec.label} [${sec.type}]`;
    wrapper.appendChild(summary);

    const pre = document.createElement("pre");
    pre.textContent = JSON.stringify(sec, null, 2);
    wrapper.appendChild(pre);

    list.appendChild(wrapper);
  });

  sectionsDiv.appendChild(list);
}

downloadBtn.addEventListener("click", () => {
  if (!lastResponse) return;
  const blob = new Blob([JSON.stringify(lastResponse, null, 2)], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "scrape_result.json";
  a.click();
  URL.revokeObjectURL(url);
});
