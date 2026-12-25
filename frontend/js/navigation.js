
document.addEventListener("DOMContentLoaded", () => {
    const currentPath = window.location.pathname;

    const navItems = document.querySelectorAll(".nav-item");

    navItems.forEach(item => {
        const link = new URL(item.href, window.location.origin);

        item.classList.toggle(
            "active",
            link.pathname === currentPath
        );
    });
});
