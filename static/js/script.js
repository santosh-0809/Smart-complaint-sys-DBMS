// =====================================
// PASSWORD SHOW / HIDE
// =====================================

function togglePassword(id, button) {

    const input = document.getElementById(id);

    if (!input) return;

    if (input.type === "password") {

        input.type = "text";
        button.textContent = "Hide";

    } else {

        input.type = "password";
        button.textContent = "Show";

    }
}


// =====================================
// COMMON MESSAGE FUNCTION
// =====================================

function showMessage(id, message, success = false) {

    const element = document.getElementById(id);

    if (element) {

        element.textContent = message;

        element.style.color = success ? "green" : "red";

        element.style.marginTop = "10px";

    }

}