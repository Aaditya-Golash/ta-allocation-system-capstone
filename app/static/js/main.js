async function handleFormSubmit(form, endpoint) {
    try {
        const formData = new FormData(form);
        const response = await fetch(endpoint, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });

        const data = await response.json();

        if (response.ok) {
            if (data.redirect) {
                window.location.href = data.redirect;
            }
        } else {
            const errorDiv = document.createElement('div');
            errorDiv.className = 'mb-4 p-4 rounded bg-red-100 text-red-700';
            errorDiv.textContent = data.message || 'An error occurred';
            form.insertBefore(errorDiv, form.firstChild);
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

function setupDarkModeToggle() {
    const toggleBtn = document.getElementById("themeToggle");
    const themeInput = document.getElementById("theme");

    if (toggleBtn && themeInput) {
        // Apply saved theme on load
        const savedTheme = themeInput.value.toLowerCase();
        if (savedTheme === "dark") {
            document.documentElement.classList.add("dark");
        }

        toggleBtn.addEventListener("click", () => {
            const isDark = document.documentElement.classList.toggle("dark");
            const newTheme = isDark ? "Dark" : "Light";
            themeInput.value = newTheme;
            toggleBtn.innerHTML = `🌓 Toggle Theme (${newTheme})`;
        });
    }
}

document.addEventListener('DOMContentLoaded', function () {
    const loginForm = document.querySelector('form[action*="login"]');
    if (loginForm) {
        loginForm.addEventListener('submit', function (e) {
            e.preventDefault();
            handleFormSubmit(this, this.action);
        });
    }

    const registerForm = document.querySelector('form[action*="register"]');
    if (registerForm) {
        registerForm.addEventListener('submit', function (e) {
            e.preventDefault();
            handleFormSubmit(this, this.action);
        });
    }

    // ✅ Setup dark mode logic if toggle is present
    setupDarkModeToggle();
});
