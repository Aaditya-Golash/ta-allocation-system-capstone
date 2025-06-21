
async function handleFormSubmit(form, endpoint) {
    try {
        const formData = new FormData(form);
        const response = await fetch(endpoint, {
            method: "POST",
            body: formData,
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        });

        const data = await response.json();
        
        if (response.ok) {
            if (data.redirect) {
                window.location.href = data.redirect;
            }
        } else {
       
            const errorDiv = document.createElement("div");
            errorDiv.className = "mb-4 p-4 rounded bg-red-100 text-red-700";
            errorDiv.textContent = data.message || "An error occurred";
            form.insertBefore(errorDiv, form.firstChild);
        }
    } catch (error) {
        console.error("Error:", error);
    }
}


document.addEventListener("DOMContentLoaded", function() {

    const loginForm = document.querySelector("form[action*=\"login\"]");
    if (loginForm) {
        loginForm.addEventListener("submit", function(e) {
            e.preventDefault();
            handleFormSubmit(this, this.action);
        });
    }

   
    const registerForm = document.querySelector("form[action*=\"register\"]");
    if (registerForm) {
        registerForm.addEventListener("submit", function(e) {
            e.preventDefault();
            handleFormSubmit(this, this.action);
        });
    }

   
});

if (typeof module !== "undefined" && module.exports) {
    module.exports = { handleFormSubmit };
}
