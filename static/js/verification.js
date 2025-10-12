// Certificate verification functionality
document.addEventListener('DOMContentLoaded', function() {
    const verificationForm = document.getElementById('verificationForm');
    if (verificationForm) {
        verificationForm.addEventListener('submit', function(e) {
            e.preventDefault();
            verifyCertificate();
        });
    }
    
    // Auto-format certificate ID
    const certIdInput = document.getElementById('certificate_id');
    if (certIdInput) {
        certIdInput.addEventListener('input', function(e) {
            this.value = this.value.toUpperCase().replace(/[^A-Z0-9]/g, '');
        });
    }
});

function verifyCertificate() {
    const certId = document.getElementById('certificate_id').value.trim();
    const submitBtn = document.querySelector('#verificationForm button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    
    if (!certId) {
        showAlert('Please enter a certificate ID', 'danger');
        return;
    }
    
    // Show loading state
    submitBtn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Verifying...';
    submitBtn.disabled = true;
    
    // Simulate API call (replace with actual API endpoint)
    setTimeout(() => {
        fetch('/verify-certificate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `certificate_id=${encodeURIComponent(certId)}`
        })
        .then(response => response.text())
        .then(html => {
            // Replace the current page content with verification result
            document.open();
            document.write(html);
            document.close();
        })
        .catch(error => {
            console.error('Verification error:', error);
            showAlert('Verification failed. Please try again.', 'danger');
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        });
    }, 1000);
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const form = document.getElementById('verificationForm');
    form.parentNode.insertBefore(alertDiv, form);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// QR code scanning functionality (placeholder)
function startQRScan() {
    if (!navigator.mediaDevices) {
        showAlert('QR code scanning not supported in your browser', 'warning');
        return;
    }
    
    showAlert('QR code scanning feature coming soon!', 'info');
}