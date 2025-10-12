// Dashboard interactive functionality
document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });

    // Chart initialization placeholder
    const chartElements = document.querySelectorAll('[data-chart]');
    if (chartElements.length > 0) {
        loadChartJS().then(() => {
            initializeCharts();
        });
    }
});

function loadChartJS() {
    return new Promise((resolve) => {
        if (typeof Chart !== 'undefined') {
            resolve();
            return;
        }
        
        const script = document.createElement('script');
        script.src = 'https://cdn.jsdelivr.net/npm/chart.js';
        script.onload = resolve;
        document.head.appendChild(script);
    });
}

function initializeCharts() {
    // Grade distribution chart
    const gradeCtx = document.getElementById('gradeChart');
    if (gradeCtx) {
        new Chart(gradeCtx, {
            type: 'doughnut',
            data: {
                labels: ['A+', 'A', 'B', 'C', 'D', 'F'],
                datasets: [{
                    data: [25, 30, 20, 15, 5, 5],
                    backgroundColor: [
                        '#28a745', '#17a2b8', '#007bff', '#ffc107', '#fd7e14', '#dc3545'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
}

// Real-time updates for dashboard
function refreshDashboardStats() {
    fetch('/api/dashboard-stats')
        .then(response => response.json())
        .then(data => {
            updateStatsDisplay(data);
        })
        .catch(error => console.error('Error refreshing stats:', error));
}

function updateStatsDisplay(stats) {
    // Update counters with animation
    animateCounter('totalStudents', stats.total);
    animateCounter('sentCertificates', stats.sent);
    animateCounter('pendingCertificates', stats.pending);
}

function animateCounter(elementId, targetValue) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    const current = parseInt(element.textContent) || 0;
    const increment = targetValue > current ? 1 : -1;
    let currentValue = current;
    
    const timer = setInterval(() => {
        currentValue += increment;
        element.textContent = currentValue;
        
        if (currentValue === targetValue) {
            clearInterval(timer);
        }
    }, 50);
}

// Export functionality
function exportReport(format) {
    const table = document.getElementById('studentsTable');
    if (!table) return;
    
    let content = '';
    const rows = table.querySelectorAll('tr');
    
    rows.forEach(row => {
        const cells = row.querySelectorAll('th, td');
        const rowData = Array.from(cells).map(cell => cell.textContent.trim()).join(',');
        content += rowData + '\n';
    });
    
    if (format === 'csv') {
        downloadCSV(content, 'students_report.csv');
    }
}

function downloadCSV(content, filename) {
    const blob = new Blob([content], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}