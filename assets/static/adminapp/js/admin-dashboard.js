// ===============================
// Dashboard Core JS
// ===============================

// Sidebar toggle for smaller screens
const sidebarToggler = document.querySelector(".js-sidebar-toggler");
if (sidebarToggler) {
    sidebarToggler.addEventListener("click", () => {
        document.body.classList.toggle("sidebar-mini");
    });
}

// Show/Hide Back to Top button
const toTopBtn = document.querySelector(".to-top");
if (toTopBtn) {
    window.addEventListener("scroll", () => {
        if (window.scrollY > 300) {
            toTopBtn.style.display = "block";
        } else {
            toTopBtn.style.display = "none";
        }
    });

    toTopBtn.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
    });
}

// ===============================
// File Upload Preview (Dataset Upload)
// ===============================
const uploadText = document.getElementById("upload-text");
const uploadFile = document.getElementById("dataset-upload");
const uploadInfo = document.getElementById("upload-info");

if (uploadFile) {
    uploadFile.addEventListener("change", function () {
        const file = this.files[0];
        if (file && uploadText) {
            uploadText.textContent = file.name;
            if (uploadInfo) uploadInfo.style.display = "none";
        }
    });
}

// ===============================
// SweetAlert2 Confirm Delete
// ===============================
function confirmDelete(deleteUrl) {
    Swal.fire({
        title: "Are you sure?",
        text: "This action cannot be undone!",
        icon: "warning",
        showCancelButton: true,
        confirmButtonColor: "#ff4757",
        cancelButtonColor: "#95a5a6",
        confirmButtonText: "Yes, delete it",
        cancelButtonText: "Cancel"
    }).then((result) => {
        if (result.isConfirmed) {
            window.location.href = deleteUrl;
        }
    });
}

// ===============================
// Tooltip & Popover (Bootstrap 5)
// ===============================
document.addEventListener("DOMContentLoaded", () => {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
});
