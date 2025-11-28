// Chart instances
const charts = {};

// Data storage
let metricsData = {
    latency: [],
    packetLoss: [],
    download: [],
    upload: [],
    jitter: [],
    dns: [],
    timestamps: []
};

// Chart configuration
const chartConfig = {
    type: 'line',
    options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: false
            },
            tooltip: {
                enabled: true
            }
        },
        scales: {
            y: {
                beginAtZero: true,
                grid: {
                    color: 'rgba(0, 0, 0, 0.1)'
                }
            },
            x: {
                display: false
            }
        },
        elements: {
            point: {
                radius: 2
            }
        }
    }
};

// Initialize charts
function initializeCharts() {
    const chartIds = ['latency', 'packet-loss', 'download', 'upload', 'jitter', 'dns'];
    
    chartIds.forEach(id => {
        const canvas = document.getElementById(`${id}-chart`);
        if (canvas) {
            charts[id] = new Chart(canvas, {
                ...chartConfig,
                data: {
                    labels: [],
                    datasets: [{
                        label: id.replace('-', ' '),
                        data: [],
                        borderColor: getColorForMetric(id),
                        backgroundColor: getColorForMetric(id, 0.1),
                        borderWidth: 2,
                        fill: true,
                        tension: 0.4
                    }]
                }
            });
        }
    });
}

// Get color for metric
function getColorForMetric(metricId, alpha = 1) {
    const colors = {
        'latency': `rgba(102, 126, 234, ${alpha})`,
        'packet-loss': `rgba(244, 67, 54, ${alpha})`,
        'download': `rgba(76, 175, 80, ${alpha})`,
        'upload': `rgba(33, 150, 243, ${alpha})`,
        'jitter': `rgba(255, 152, 0, ${alpha})`,
        'dns': `rgba(156, 39, 176, ${alpha})`
    };
    return colors[metricId] || `rgba(100, 100, 100, ${alpha})`;
}

// Update metric display
function updateMetricValue(elementId, value, unit = '') {
    const element = document.getElementById(elementId);
    if (element && value !== null && value !== undefined) {
        element.textContent = value.toFixed(2);
        
        // Add color coding based on value
        element.className = 'metric-value';
        if (elementId.includes('latency')) {
            if (value < 50) element.classList.add('good');
            else if (value < 100) element.classList.add('warning');
            else element.classList.add('bad');
        } else if (elementId.includes('packet-loss')) {
            if (value < 1) element.classList.add('good');
            else if (value < 5) element.classList.add('warning');
            else element.classList.add('bad');
        } else if (elementId.includes('jitter')) {
            if (value < 10) element.classList.add('good');
            else if (value < 30) element.classList.add('warning');
            else element.classList.add('bad');
        } else if (elementId.includes('dns')) {
            if (value < 50) element.classList.add('good');
            else if (value < 100) element.classList.add('warning');
            else element.classList.add('bad');
        }
    } else if (element) {
        element.textContent = '--';
        element.className = 'metric-value';
    }
}

// Update charts with new data
function updateCharts(metrics) {
    const timestamp = new Date().toLocaleTimeString();
    
    // Update latency chart
    if (metrics.ping && metrics.ping.latency !== null && metrics.ping.latency !== undefined) {
        metricsData.latency.push(metrics.ping.latency);
        metricsData.timestamps.push(timestamp);
        updateMetricValue('latency-value', metrics.ping.latency);
        
        if (charts['latency']) {
            charts['latency'].data.labels.push(timestamp);
            charts['latency'].data.datasets[0].data.push(metrics.ping.latency);
            
            // Keep only last 20 data points
            if (charts['latency'].data.labels.length > 20) {
                charts['latency'].data.labels.shift();
                charts['latency'].data.datasets[0].data.shift();
            }
            charts['latency'].update('none');
        }
    }
    
    // Update packet loss chart
    if (metrics.ping && metrics.ping.packet_loss !== null && metrics.ping.packet_loss !== undefined) {
        metricsData.packetLoss.push(metrics.ping.packet_loss);
        updateMetricValue('packet-loss-value', metrics.ping.packet_loss);
        
        if (charts['packet-loss']) {
            charts['packet-loss'].data.labels.push(timestamp);
            charts['packet-loss'].data.datasets[0].data.push(metrics.ping.packet_loss);
            
            if (charts['packet-loss'].data.labels.length > 20) {
                charts['packet-loss'].data.labels.shift();
                charts['packet-loss'].data.datasets[0].data.shift();
            }
            charts['packet-loss'].update('none');
        }
    }
    
    // Update download speed chart
    if (metrics.speed && metrics.speed.download !== null && metrics.speed.download !== undefined) {
        metricsData.download.push(metrics.speed.download);
        updateMetricValue('download-value', metrics.speed.download);
        
        if (charts['download']) {
            charts['download'].data.labels.push(timestamp);
            charts['download'].data.datasets[0].data.push(metrics.speed.download);
            
            if (charts['download'].data.labels.length > 20) {
                charts['download'].data.labels.shift();
                charts['download'].data.datasets[0].data.shift();
            }
            charts['download'].update('none');
        }
    }
    
    // Update upload speed chart
    if (metrics.speed && metrics.speed.upload !== null && metrics.speed.upload !== undefined) {
        metricsData.upload.push(metrics.speed.upload);
        updateMetricValue('upload-value', metrics.speed.upload);
        
        if (charts['upload']) {
            charts['upload'].data.labels.push(timestamp);
            charts['upload'].data.datasets[0].data.push(metrics.speed.upload);
            
            if (charts['upload'].data.labels.length > 20) {
                charts['upload'].data.labels.shift();
                charts['upload'].data.datasets[0].data.shift();
            }
            charts['upload'].update('none');
        }
    }
    
    // Update jitter chart
    if (metrics.ping && metrics.ping.jitter !== null && metrics.ping.jitter !== undefined) {
        metricsData.jitter.push(metrics.ping.jitter);
        updateMetricValue('jitter-value', metrics.ping.jitter);
        
        if (charts['jitter']) {
            charts['jitter'].data.labels.push(timestamp);
            charts['jitter'].data.datasets[0].data.push(metrics.ping.jitter);
            
            if (charts['jitter'].data.labels.length > 20) {
                charts['jitter'].data.labels.shift();
                charts['jitter'].data.datasets[0].data.shift();
            }
            charts['jitter'].update('none');
        }
    }
    
    // Update DNS lookup chart
    if (metrics.dns && metrics.dns.lookup_time !== null && metrics.dns.lookup_time !== undefined) {
        metricsData.dns.push(metrics.dns.lookup_time);
        updateMetricValue('dns-value', metrics.dns.lookup_time);
        
        if (charts['dns']) {
            charts['dns'].data.labels.push(timestamp);
            charts['dns'].data.datasets[0].data.push(metrics.dns.lookup_time);
            
            if (charts['dns'].data.labels.length > 20) {
                charts['dns'].data.labels.shift();
                charts['dns'].data.datasets[0].data.shift();
            }
            charts['dns'].update('none');
        }
    }
}

// Fetch metrics from API
async function fetchMetrics() {
    try {
        const response = await fetch('/api/metrics');
        const data = await response.json();
        
        if (data.current && Object.keys(data.current).length > 0) {
            updateCharts(data.current);
            updateStatus(true);
        }
    } catch (error) {
        console.error('Error fetching metrics:', error);
        updateStatus(false);
    }
}

// Update status indicator
function updateStatus(isActive) {
    const statusDot = document.getElementById('status-dot');
    const statusText = document.getElementById('status-text');
    
    if (statusDot && statusText) {
        if (isActive) {
            statusDot.classList.add('active');
            statusDot.classList.remove('inactive');
            statusText.textContent = 'Monitoring Active';
        } else {
            statusDot.classList.add('inactive');
            statusDot.classList.remove('active');
            statusText.textContent = 'Monitoring Inactive';
        }
    }
}

// Start monitoring
async function startMonitoring() {
    try {
        const response = await fetch('/api/start', { method: 'POST' });
        const data = await response.json();
        console.log('Monitoring started:', data);
    } catch (error) {
        console.error('Error starting monitoring:', error);
    }
}

// Stop monitoring
async function stopMonitoring() {
    try {
        const response = await fetch('/api/stop', { method: 'POST' });
        const data = await response.json();
        console.log('Monitoring stopped:', data);
    } catch (error) {
        console.error('Error stopping monitoring:', error);
    }
}

// Check status
async function checkStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        updateStatus(data.scanning);
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeCharts();
    
    // Set up button handlers
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    
    if (startBtn) {
        startBtn.addEventListener('click', startMonitoring);
    }
    
    if (stopBtn) {
        stopBtn.addEventListener('click', stopMonitoring);
    }
    
    // Check initial status
    checkStatus();
    
    // Start fetching metrics every 2.5 seconds
    setInterval(fetchMetrics, 2500);
    
    // Check status periodically
    setInterval(checkStatus, 5000);
    
    // Initial fetch
    fetchMetrics();
});

