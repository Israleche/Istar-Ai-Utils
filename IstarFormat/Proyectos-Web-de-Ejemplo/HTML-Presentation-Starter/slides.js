"use strict";

const slides = Array.from(document.querySelectorAll(".slide"));
const previousButton = document.querySelector("#previous");
const nextButton = document.querySelector("#next");
const status = document.querySelector("#slide-status");
let currentSlide = 0;

function showSlide(index) {
    currentSlide = Math.max(0, Math.min(index, slides.length - 1));

    slides.forEach((slide, slideIndex) => {
        const isCurrent = slideIndex === currentSlide;
        slide.hidden = !isCurrent;
        slide.classList.toggle("is-active", isCurrent);
    });

    previousButton.disabled = currentSlide === 0;
    nextButton.disabled = currentSlide === slides.length - 1;
    status.textContent = `Slide ${currentSlide + 1} of ${slides.length}`;
    history.replaceState(null, "", `#slide-${currentSlide + 1}`);
}

previousButton.addEventListener("click", () => showSlide(currentSlide - 1));
nextButton.addEventListener("click", () => showSlide(currentSlide + 1));

document.addEventListener("keydown", (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;

    if (event.key === "ArrowRight" || event.key === "PageDown") {
        event.preventDefault();
        showSlide(currentSlide + 1);
    } else if (event.key === "ArrowLeft" || event.key === "PageUp") {
        event.preventDefault();
        showSlide(currentSlide - 1);
    } else if (event.key === "Home") {
        showSlide(0);
    } else if (event.key === "End") {
        showSlide(slides.length - 1);
    }
});

const initialSlide = Number(location.hash.match(/^#slide-(\d+)$/)?.[1] || 1);
showSlide(initialSlide - 1);

// Keep the view in sync when only the hash changes (deep link edited in place).
window.addEventListener("hashchange", () => {
    const match = location.hash.match(/^#slide-(\d+)$/);
    if (match) showSlide(Number(match[1]) - 1);
});
