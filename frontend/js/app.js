
document.addEventListener("DOMContentLoaded", () => {
    console.log("PromptLab initialized successfully.");

    // Welcome accessibility
    const welcomeTitle = document.querySelector(".welcome-content h1");

    if (welcomeTitle) {
        welcomeTitle.setAttribute(
            "aria-label",
            "Think better. Prompt smarter."
        );
    }

    // Dashboard statistics animation
    const statCards = document.querySelectorAll(".stat-card");

    if ("IntersectionObserver" in window) {
        const observer = new IntersectionObserver(entries => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.15 });

        statCards.forEach(card => observer.observe(card));
    } else {
        statCards.forEach(card => card.classList.add("visible"));
    }
});
