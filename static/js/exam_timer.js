document.addEventListener("DOMContentLoaded", () => {
  const timerEl = document.getElementById("exam-timer");
  const formEl = document.getElementById("exam-form");
  if (!timerEl || !formEl) return;

  let remaining = parseInt(timerEl.dataset.remaining || "0", 10);

  const renderTime = () => {
    const mins = Math.floor(remaining / 60);
    const secs = remaining % 60;
    timerEl.textContent = `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  };

  renderTime();

  const interval = setInterval(() => {
    remaining -= 1;
    if (remaining <= 0) {
      clearInterval(interval);
      timerEl.textContent = "00:00";
      formEl.submit();
      return;
    }
    renderTime();
  }, 1000);
});