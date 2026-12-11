document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".flash").forEach((message) => {
    setTimeout(() => {
      message.style.transition = "opacity .4s";
      message.style.opacity = "0";
      setTimeout(() => message.remove(), 450);
    }, 4500);
  });
});
