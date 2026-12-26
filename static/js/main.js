// Toast helper
const toastEl = document.getElementById("toast");
let toastTimer;
function showToast(msg, bad = false) {
  toastEl.textContent = msg;
  toastEl.classList.toggle("bad", bad);
  toastEl.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2600);
}

// Add to cart without reloading the page
document.querySelectorAll("form.add-form").forEach((form) => {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    try {
      const res = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      const data = await res.json();
      showToast(data.message, !data.ok);
      const badge = document.getElementById("cart-badge");
      badge.textContent = data.count;
      badge.hidden = data.count === 0;
      badge.classList.remove("bump");
      void badge.offsetWidth; // restart animation
      badge.classList.add("bump");
    } catch (err) {
      form.submit(); // fall back to a normal page load
    } finally {
      btn.disabled = false;
    }
  });
});

// Quantity steppers (+ / -)
document.querySelectorAll(".qty").forEach((box) => {
  const input = box.querySelector("input");
  box.querySelectorAll("button[data-step]").forEach((b) => {
    b.addEventListener("click", () => {
      const min = Number(input.min || 0);
      const max = Number(input.max || 99);
      const next = Number(input.value || 0) + Number(b.dataset.step);
      input.value = Math.min(max, Math.max(min, next));
    });
  });
});
