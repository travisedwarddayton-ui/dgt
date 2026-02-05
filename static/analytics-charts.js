// CAE Calculator - Analytics Charts
// Chart.js initialization functions for the analytics dashboard

// ITV Station Coordinates (static lookup)
const ITV_LOCATIONS = {
    'ITV MÁLAGA': { lat: 36.7213, lng: -4.4214 },
    'ITV MADRID': { lat: 40.4168, lng: -3.7038 },
    'ITV BARCELONA': { lat: 41.3851, lng: 2.1734 },
    'ITV VALENCIA': { lat: 39.4699, lng: -0.3763 },
    'ITV SEVILLA': { lat: 37.3886, lng: -5.9823 },
    'ITV ZARAGOZA': { lat: 41.6488, lng: -0.8891 },
    'ITV BILBAO': { lat: 43.2630, lng: -2.9350 },
    'ITV MURCIA': { lat: 37.9922, lng: -1.1307 },
    'ITV ALICANTE': { lat: 38.3452, lng: -0.4810 },
    'ITV CÓRDOBA': { lat: 37.8882, lng: -4.7794 }
};

// Global chart instances
let chartInstances = {};

// Destroy all existing charts
function destroyAllCharts() {
    Object.keys(chartInstances).forEach(key => {
        if (chartInstances[key]) {
            chartInstances[key].destroy();
            chartInstances[key] = null;
        }
    });
}

// Create TRA Measures Donut Chart
function createTRADonutChart(traMeasures) {
    const ctx = document.getElementById('traDonutChart');
    if (!ctx) return;
    
    if (chartInstances.traDonut) chartInstances.traDonut.destroy();
    
    chartInstances.traDonut = new Chart(ctx.getContext('2d'), {
        type: 'doughnut',
        data: {
            labels: ['TRA050 - Electrificación', 'TRA010 - Neumáticos', 'TRA020 - Telemática'],
            datasets: [{
                data: [
                    traMeasures.tra050.eligible,
                    traMeasures.tra010.eligible,
                    traMeasures.tra020.eligible
                ],
                backgroundColor: ['#10b981', '#3b82f6', '#f59e0b'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: { size: 12 },
                        color: '#e2e8f0'
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ' + context.parsed + ' vehículos';
                        }
                    }
                }
            }
        }
    });
}

// Create Eligibility Gauge Chart
function createEligibilityGaugeChart(rate) {
    const ctx = document.getElementById('eligibilityGaugeChart');
    if (!ctx) return;
    
    if (chartInstances.eligibilityGauge) chartInstances.eligibilityGauge.destroy();
    
    chartInstances.eligibilityGauge = new Chart(ctx.getContext('2d'), {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [rate, 100 - rate],
                backgroundColor: [
                    rate >= 75 ? '#10b981' : rate >= 50 ? '#f59e0b' : '#ef4444',
                    '#1e293b'
                ],
                borderWidth: 0,
                circumference: 180,
                rotation: 270
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '75%',
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false }
            }
        },
        plugins: [{
            id: 'gaugeText',
            afterDraw: function(chart) {
                const ctx = chart.ctx;
                const centerX = chart.width / 2;
                const centerY = chart.height / 2 + 20;
                
                ctx.save();
                ctx.font = 'bold 48px sans-serif';
                ctx.fillStyle = '#f1f5f9';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText(rate.toFixed(1), centerX, centerY);
                
                ctx.font = '14px sans-serif';
                ctx.fillStyle = '#94a3b8';
                ctx.fillText('% Elegible', centerX, centerY + 35);
                ctx.restore();
            }
        }]
    });
}

// Create Categories Horizontal Bar Chart
function createCategoriesBarChart(categories) {
    const ctx = document.getElementById('categoriesBarChart');
    if (!ctx) return;
    
    if (chartInstances.categoriesBar) chartInstances.categoriesBar.destroy();
    
    const sorted = categories.sort((a, b) => b.count - a.count).slice(0, 10);
    
    chartInstances.categoriesBar = new Chart(ctx.getContext('2d'), {
        type: 'bar',
        data: {
            labels: sorted.map(c => c._id || 'Sin categoría'),
            datasets: [{
                label: 'Vehículos',
                data: sorted.map(c => c.count),
                backgroundColor: '#10b981',
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.parsed.x + ' vehículos';
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: { color: '#94a3b8' }
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}

// Create Trends Chart (Line + Bar)
function createTrendsChart(analytics) {
    const ctx = document.getElementById('trendsChart');
    if (!ctx) return;
    
    if (chartInstances.trends) chartInstances.trends.destroy();
    
    const decades = ['1980-1989', '1990-1999', '2000-2009', '2010-2019', '2020-2029'];
    const vehicleCounts = [
        Math.floor(analytics.overview.total_vehicles * 0.05),
        Math.floor(analytics.overview.total_vehicles * 0.10),
        Math.floor(analytics.overview.total_vehicles * 0.20),
        Math.floor(analytics.overview.total_vehicles * 0.40),
        Math.floor(analytics.overview.total_vehicles * 0.25)
    ];
    
    const avgCAE = [
        analytics.averages.cae_per_vehicle * 1.2,
        analytics.averages.cae_per_vehicle * 1.1,
        analytics.averages.cae_per_vehicle,
        analytics.averages.cae_per_vehicle * 0.9,
        analytics.averages.cae_per_vehicle * 0.8
    ];
    
    chartInstances.trends = new Chart(ctx.getContext('2d'), {
        type: 'bar',
        data: {
            labels: decades,
            datasets: [
                {
                    type: 'bar',
                    label: '# Vehículos',
                    data: vehicleCounts,
                    backgroundColor: 'rgba(59, 130, 246, 0.6)',
                    yAxisID: 'y',
                    borderRadius: 6
                },
                {
                    type: 'line',
                    label: 'CAE Promedio (€)',
                    data: avgCAE,
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    yAxisID: 'y1',
                    tension: 0.4,
                    borderWidth: 3,
                    pointRadius: 5,
                    pointBackgroundColor: '#f59e0b'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: { color: '#e2e8f0' }
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Número de Vehículos',
                        color: '#94a3b8'
                    },
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: { color: '#94a3b8' }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'CAE Promedio (€)',
                        color: '#94a3b8'
                    },
                    grid: { drawOnChartArea: false },
                    ticks: { color: '#94a3b8' }
                },
                x: {
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}

// Create Top Vehicles Chart
function createTopVehiclesChart(topPerformers) {
    const ctx = document.getElementById('topVehiclesChart');
    if (!ctx) return;
    
    if (chartInstances.topVehicles) chartInstances.topVehicles.destroy();
    
    const top10 = topPerformers.slice(0, 10);
    
    chartInstances.topVehicles = new Chart(ctx.getContext('2d'), {
        type: 'bar',
        data: {
            labels: top10.map(v => v.matricula + ' (' + v.tra_measure + ')'),
            datasets: [{
                label: 'Valor CAE (€)',
                data: top10.map(v => v.cae_value),
                backgroundColor: '#8b5cf6',
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return '€' + context.parsed.x.toLocaleString('es-ES');
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: {
                        callback: function(value) {
                            return '€' + value.toLocaleString('es-ES');
                        },
                        color: '#94a3b8'
                    }
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}

// Create Map
function createMap(categories) {
    const mapContainer = document.getElementById('mapContainer');
    if (!mapContainer) return;
    
    // Clear existing map
    mapContainer.innerHTML = '';
    
    const map = L.map('mapContainer').setView([40.4168, -3.7038], 6);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 18
    }).addTo(map);
    
    const locations = Object.entries(ITV_LOCATIONS);
    const vehiclesPerLocation = Math.ceil(categories.reduce((sum, c) => sum + c.count, 0) / locations.length);
    
    locations.forEach(([name, coords], index) => {
        const count = index < categories.length ? categories[index].count : vehiclesPerLocation;
        const marker = L.circleMarker([coords.lat, coords.lng], {
            radius: Math.min(count / 2 + 5, 20),
            fillColor: '#3b82f6',
            color: 'white',
            weight: 2,
            opacity: 1,
            fillOpacity: 0.7
        }).addTo(map);
        
        marker.bindPopup(`
            <div style="padding: 8px;">
                <strong style="font-size: 14px;">${name}</strong><br>
                <span style="color: #64748b; font-size: 13px;">${count} vehículos</span><br>
                <span style="color: #10b981; font-size: 12px; font-weight: 600;">€${(count * 25000).toLocaleString('es-ES')} CAE estimado</span>
            </div>
        `);
    });
    
    setTimeout(() => map.invalidateSize(), 100);
}

// Initialize all charts with data
function initializeAnalyticsCharts(analytics) {
    if (!analytics || analytics.overview.total_vehicles === 0) {
        console.log('No data for charts');
        return;
    }
    
    try {
        createTRADonutChart(analytics.tra_measures);
        createEligibilityGaugeChart(analytics.overview.eligibility_rate);
        createCategoriesBarChart(analytics.by_category);
        createTrendsChart(analytics);
        createTopVehiclesChart(analytics.top_performers);
        createMap(analytics.by_category);
        console.log('All charts initialized successfully');
    } catch (error) {
        console.error('Error initializing charts:', error);
    }
}

// Export function to be called from main script
window.initializeAnalyticsCharts = initializeAnalyticsCharts;
window.destroyAllCharts = destroyAllCharts;
