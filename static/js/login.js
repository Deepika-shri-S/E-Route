// Get the login form and its elements
const loginForm = document.getElementById("loginForm");

const usernameInput = document.getElementById("username");
const passwordInput = document.getElementById("password");

const errorMessage = document.getElementById("errorMessage");
const successMessage = document.getElementById("successMessage");

const togglePassword = document.getElementById("togglePassword");

const adminOption = document.getElementById("adminOption");
const agentOption = document.getElementById("agentOption");


// 1. Update the selected role's appearance

const roleInputs = document.querySelectorAll('input[name="role"]');

roleInputs.forEach((input) => {
    input.addEventListener("change", function () {

        adminOption.classList.remove("selected");
        agentOption.classList.remove("selected");

        if (this.value === "admin") {
            adminOption.classList.add("selected");
        } else {
            agentOption.classList.add("selected");
        }

        clearMessages();
    });
});


// 2. Show or hide the password

togglePassword.addEventListener("click", function () {

    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        togglePassword.textContent = "Hide";
        togglePassword.setAttribute("aria-label", "Hide password");
    } else {
        passwordInput.type = "password";
        togglePassword.textContent = "Show";
        togglePassword.setAttribute("aria-label", "Show password");
    }

});


// 3. Hide old messages

function clearMessages() {
    errorMessage.style.display = "none";
    successMessage.style.display = "none";
}



// 4. Handle login form submission

loginForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    clearMessages();

    const username = usernameInput.value.trim();
    const password = passwordInput.value;

    const selectedRole = document.querySelector(
        'input[name="role"]:checked'
    ).value;

    if (username === "") {
        showError("Please enter your username.");
        usernameInput.focus();
        return;
    }

    if (password === "") {
        showError("Please enter your password.");
        passwordInput.focus();
        return;
    }

    try {

        const response = await fetch("/api/login", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                username: username,
                password: password,
                role: selectedRole
            })
        });

        const result = await response.json();

        if (result.success) {

            successMessage.textContent = result.message;
            successMessage.style.display = "block";

            window.location.href = result.redirect;

        } else {

            showError(result.message);

        }

    } catch (error) {

        showError("Unable to connect to the server. Please try again.");

    }

});


function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = "block";
}