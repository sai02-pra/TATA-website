
/* =====================================
   TATA ONE - EMPLOYEE PORTAL
   JavaScript Functionality
===================================== */


/* GET HTML ELEMENTS */

const sidebar = document.getElementById("sidebar");

const menuBtn = document.getElementById("menuBtn");

const searchInput = document.getElementById("searchInput");

const notificationBtn = document.getElementById("notificationBtn");

const toast = document.getElementById("toast");


/* =====================================
   1. MOBILE SIDEBAR MENU
===================================== */

if (menuBtn && sidebar) {

    menuBtn.addEventListener("click", function () {

        sidebar.classList.toggle("open");

    });

}


// Close sidebar after clicking a navigation link

document.querySelectorAll(".nav-link").forEach(function(link) {

    link.addEventListener("click", function() {

        if (window.innerWidth <= 800) {

            sidebar.classList.remove("open");

        }

    });

});


// Close sidebar when clicking outside it

document.addEventListener("click", function(event) {

    if (
        window.innerWidth <= 800 &&
        sidebar &&
        menuBtn &&
        !sidebar.contains(event.target) &&
        !menuBtn.contains(event.target)
    ) {

        sidebar.classList.remove("open");

    }

});


/* =====================================
   2. ACTIVE NAVIGATION HIGHLIGHT
===================================== */

const navLinks = document.querySelectorAll(".nav-link");

navLinks.forEach(function(link) {

    link.addEventListener("click", function() {

        navLinks.forEach(function(item) {

            item.classList.remove("active");

        });

        this.classList.add("active");

    });

});


/* =====================================
   3. EMPLOYEE SEARCH FUNCTIONALITY
===================================== */

if (searchInput) {

    searchInput.addEventListener("keydown", function(event) {

        if (event.key === "Enter") {

            const searchValue = searchInput.value
                .trim()
                .toLowerCase();

            if (searchValue === "") {

                showToast("Please enter something to search.");

                return;

            }

            const searchableElements = document.querySelectorAll(
                ".quick-card, .news-item, .event, .nav-link, .benefit-item, .announcement-content, .people-content, .learning-panel"
            );

            let found = false;

            searchableElements.forEach(function(element) {

                if (
                    !found &&
                    element.innerText.toLowerCase().includes(searchValue)
                ) {

                    element.scrollIntoView({

                        behavior: "smooth",

                        block: "center"

                    });

                    element.style.outline = "2px solid #1769aa";

                    element.style.outlineOffset = "4px";

                    setTimeout(function() {

                        element.style.outline = "";

                        element.style.outlineOffset = "";

                    }, 2000);

                    found = true;

                }

            });


            if (found) {

                showToast("Search result found!");

            } else {

                showToast("No matching results found.");

            }

        }

    });

}


/* =====================================
   4. NOTIFICATION FUNCTIONALITY
===================================== */

if (notificationBtn) {

    notificationBtn.addEventListener("click", function() {

        showToast(
            "You are all caught up! No new notifications."
        );

    });

}


/* =====================================
   5. TOAST MESSAGE FUNCTION
===================================== */

function showToast(message) {

    if (!toast) return;

    toast.textContent = message;

    toast.classList.add("show");

    clearTimeout(window.toastTimer);

    window.toastTimer = setTimeout(function() {

        toast.classList.remove("show");

    }, 3000);

}


/* =====================================
   6. QUICK ACCESS CARD INTERACTION
===================================== */

document.querySelectorAll(".quick-card").forEach(function(card) {

    card.addEventListener("click", function() {

        const title = card.querySelector("h3");

        if (title) {

            showToast("Opening " + title.textContent + "...");

        }

    });

});


/* =====================================
   7. WELCOME MESSAGE
===================================== */

window.addEventListener("load", function() {

    console.log(
        "Welcome to TATA ONE Employee Portal!"
    );

});


/* =====================================
   8. PROFILE BUTTON
===================================== */

const profile = document.querySelector(".profile");

if (profile) {

    profile.style.cursor = "pointer";

    profile.addEventListener("click", function() {

        showToast("Employee profile demo.");

    });

}


/* =====================================
   9. RESPONSIVE SIDEBAR
===================================== */

window.addEventListener("resize", function() {

    if (window.innerWidth > 800 && sidebar) {

        sidebar.classList.remove("open");

    }

});


/* =====================================
   10. SMOOTH SCROLLING
===================================== */

document.querySelectorAll('a[href^="#"]').forEach(function(link) {

    link.addEventListener("click", function(event) {

        const targetId = this.getAttribute("href");

        if (!targetId || targetId === "#") return;

        const target = document.querySelector(targetId);

        if (target) {

            event.preventDefault();

            target.scrollIntoView({

                behavior: "smooth",

                block: "start"

            });

        }

    });

});


/* =====================================
   WEBSITE INITIALIZATION
===================================== */

console.log("TATA ONE website initialized successfully.");

