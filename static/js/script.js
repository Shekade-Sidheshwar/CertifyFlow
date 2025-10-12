// JavaScript for Certificate Automation System

document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Confirm before deleting template
    const deleteForms = document.querySelectorAll('form[action*="delete"]');
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!confirm('Are you sure you want to delete this template? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });

    // File upload validation
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            const file = this.files[0];
            if (file) {
                const fileSize = file.size / 1024 / 1024; // in MB
                if (fileSize > 10) {
                    alert('File size must be less than 10MB');
                    this.value = '';
                }
                
                // Validate file type for Excel uploads
                if (this.accept.includes('.xlsx') && !file.name.endsWith('.xlsx') && !file.name.endsWith('.xls')) {
                    alert('Please upload an Excel file (.xlsx or .xls)');
                    this.value = '';
                }
            }
        });
    });

    // Bulk action confirmation
    const bulkSendBtn = document.querySelector('a[href*="bulk-send"]');
    if (bulkSendBtn) {
        bulkSendBtn.addEventListener('click', function(e) {
            if (!confirm('This will send certificates to all unsent students. Continue?')) {
                e.preventDefault();
            }
        });
    }
});

// Utility functions
function showLoading(message = 'Processing...') {
    // You can implement a loading spinner here
    console.log(message);
}

function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
}
