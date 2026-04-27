const form = document.querySelector("#screeningForm");
const statusMessage = document.querySelector("#statusMessage");
const submitButton = document.querySelector("#submitButton");
const candidateTable = document.querySelector("#candidateTable");
const emptyState = document.querySelector("#emptyState");
const candidateCount = document.querySelector("#candidateCount");
const scoreFilter = document.querySelector("#scoreFilter");
const skillFilter = document.querySelector("#skillFilter");
const applyFilters = document.querySelector("#applyFilters");

function chipList(items, className = "") {
  if (!items.length) {
    return "<span class=\"candidate-meta\">None</span>";
  }

  return `<div class="chips">${items.map((item) => `<span class="chip ${className}">${item}</span>`).join("")}</div>`;
}

function renderCandidates(candidates) {
  candidateCount.textContent = candidates.length;
  emptyState.style.display = candidates.length ? "none" : "block";
  candidateTable.innerHTML = candidates
    .map(
      (candidate) => `
        <tr>
          <td>
            <span class="candidate-name">${candidate.name}</span>
            <span class="candidate-meta">${candidate.email || "No email"} ${candidate.phone ? ` - ${candidate.phone}` : ""}</span>
          </td>
          <td><span class="score">${candidate.score}%</span></td>
          <td>${chipList(candidate.matched_skills.length ? candidate.matched_skills : candidate.skills)}</td>
          <td>${chipList(candidate.missing_skills, "missing")}</td>
          <td><a class="link-button" href="${candidate.download_url}">Download</a></td>
          <td><button class="delete-button" type="button" data-id="${candidate.id}">Delete</button></td>
        </tr>
      `
    )
    .join("");
}

async function loadCandidates() {
  const params = new URLSearchParams();
  if (scoreFilter.value) {
    params.set("min_score", scoreFilter.value);
  }
  if (skillFilter.value.trim()) {
    params.set("skill", skillFilter.value.trim());
  }

  const response = await fetch(`/api/candidates?${params.toString()}`);
  const data = await response.json();
  renderCandidates(data.candidates || []);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  submitButton.disabled = true;
  statusMessage.textContent = "Screening resumes...";

  try {
    const response = await fetch("/api/upload", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Upload failed.");
    }

    const uploaded = data.candidates.length;
    const failed = data.errors.length;
    statusMessage.textContent = `Processed ${uploaded} resume${uploaded === 1 ? "" : "s"}${failed ? `, ${failed} failed` : ""}.`;
    form.reset();
    await loadCandidates();
  } catch (error) {
    statusMessage.textContent = error.message;
  } finally {
    submitButton.disabled = false;
  }
});

candidateTable.addEventListener("click", async (event) => {
  if (!event.target.matches(".delete-button")) {
    return;
  }

  const id = event.target.dataset.id;
  await fetch(`/api/candidates/${id}`, { method: "DELETE" });
  await loadCandidates();
});

applyFilters.addEventListener("click", loadCandidates);
loadCandidates();
