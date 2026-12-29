const menuButton = document.querySelector(".menu-button");
const nav = document.querySelector(".nav");

menuButton?.addEventListener("click", () => {
  const isOpen = nav.classList.toggle("open");
  menuButton.setAttribute("aria-expanded", String(isOpen));
});

nav?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => {
    nav.classList.remove("open");
    menuButton?.setAttribute("aria-expanded", "false");
  });
});

const timelineItems = document.querySelectorAll(".timeline-item");
const timelineYear = document.querySelector("#timeline-year");
const timelineTitle = document.querySelector("#timeline-title");
const timelineCopy = document.querySelector("#timeline-copy");

timelineItems.forEach((item) => {
  item.addEventListener("click", () => {
    timelineItems.forEach((other) => other.classList.remove("active"));
    item.classList.add("active");
    timelineYear.textContent = item.dataset.year;
    timelineTitle.textContent = item.dataset.title;
    timelineCopy.textContent = item.dataset.copy;
  });
});
