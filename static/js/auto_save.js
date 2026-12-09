document.addEventListener("DOMContentLoaded", () => {
  const formEl = document.getElementById("exam-form");
  const statusEl = document.getElementById("save-status");
  const blocks = Array.from(document.querySelectorAll(".question-block"));
  const prevBtn = document.getElementById("prev-q-btn");
  const nextBtn = document.getElementById("next-q-btn");

  if (!formEl) return;

  const attemptId = formEl.dataset.attemptId;
  const csrfInput = formEl.querySelector("input[name='csrfmiddlewaretoken']");
  const csrfToken = csrfInput ? csrfInput.value : "";

  let currentIndex = 0;
  const showQuestion = (idx) => {
    if (!blocks.length) return;
    currentIndex = Math.max(0, Math.min(idx, blocks.length - 1));
    blocks.forEach((b, i) => b.classList.toggle("d-none", i !== currentIndex));
  };

  if (prevBtn) prevBtn.addEventListener("click", () => showQuestion(currentIndex - 1));
  if (nextBtn) nextBtn.addEventListener("click", () => showQuestion(currentIndex + 1));

  document.querySelectorAll(".auto-save-choice").forEach((input) => {
    input.addEventListener("change", async () => {
      const payload = {
        question_id: parseInt(input.dataset.questionId, 10),
        choice_id: parseInt(input.dataset.choiceId, 10),
      };

      if (statusEl) statusEl.textContent = "Saving...";

      try {
        const res = await fetch(`/api/v1/attempts/${attemptId}/save-answer/`, {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken,
          },
          body: JSON.stringify(payload),
        });
        if (statusEl) {
          statusEl.textContent = res.ok ? "Saved" : "Save failed";
        }
      } catch (err) {
        if (statusEl) statusEl.textContent = "Offline / retry on submit";
      }
    });
  });
});