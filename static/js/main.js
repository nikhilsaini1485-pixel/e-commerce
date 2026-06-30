// main.js: Client-side interactive scripts for TimeZone Store

document.addEventListener('DOMContentLoaded', function() {
    console.log("TimeZone: Premium Store frontend scripts active.");

    // Initialize Bootstrap tooltips if any
    let tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Fade out flash messages automatically after 5 seconds
    setTimeout(function() {
        let alerts = document.querySelectorAll('.toast-container-custom .alert');
        alerts.forEach(function(alert) {
            let bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
});
