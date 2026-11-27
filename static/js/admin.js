
// =====================================
// E-ROUTE ADMIN DASHBOARD JAVASCRIPT
// =====================================


// 1. DISPLAY CURRENT DATE

const dateElement = document.getElementById("currentDate");

if (dateElement) {
    const today = new Date();

    const options = {
        weekday: "short",
        year: "numeric",
        month: "short",
        day: "numeric"
    };

    dateElement.textContent = today.toLocaleDateString(
        "en-IN",
        options
    );
}


// 2. MOBILE SIDEBAR TOGGLE

const menuButton = document.getElementById("menuButton");
const sidebar = document.querySelector(".sidebar");

if (menuButton && sidebar) {
    menuButton.addEventListener("click", function () {
        sidebar.classList.toggle("open");
    });
}


// 3. CLOSE SIDEBAR AFTER CLICKING A LINK

const navigationLinks = document.querySelectorAll(".sidebar a");

navigationLinks.forEach(function (link) {
    link.addEventListener("click", function () {

        if (window.innerWidth <= 850 && sidebar) {
            sidebar.classList.remove("open");
        }

    });
});


// 4. DISPLAY ADMIN NAME

const adminName = document.getElementById("adminName");

if (adminName) {
    adminName.textContent = "Administrator";
}

