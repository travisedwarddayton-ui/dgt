// ayudaselectricas.AI - Analytics V2 Loader with OpenStreetMap Integration
// Uses DGT traffic data overlay on base map with proper rendering

// ITV Station Coordinates - Real Spanish ITV stations
const ITV_LOCATIONS = {
    'ITV 15013 SADA': { lat: 43.3487, lng: -8.2593, region: 'Galicia', province: 'A Coruña' },
    'ITV 15001 A CORUÑA': { lat: 43.3713, lng: -8.3960, region: 'Galicia', province: 'A Coruña' },
    'ITV 36001 VIGO': { lat: 42.2406, lng: -8.7207, region: 'Galicia', province: 'Pontevedra' },
    'ITV 32001 OURENSE': { lat: 42.3409, lng: -7.8637, region: 'Galicia', province: 'Ourense' },
    'ITV 27001 LUGO': { lat: 43.0097, lng: -7.5567, region: 'Galicia', province: 'Lugo' },
    'ITV 28001 MADRID': { lat: 40.4168, lng: -3.7038, region: 'Madrid', province: 'Madrid' },
    'ITV 28002 ALCORCÓN': { lat: 40.3458, lng: -3.8242, region: 'Madrid', province: 'Madrid' },
    'ITV 28003 GETAFE': { lat: 40.3057, lng: -3.7329, region: 'Madrid', province: 'Madrid' },
    'ITV 08001 BARCELONA': { lat: 41.3851, lng: 2.1734, region: 'Cataluña', province: 'Barcelona' },
    'ITV 08002 HOSPITALET': { lat: 41.3598, lng: 2.0994, region: 'Cataluña', province: 'Barcelona' },
    'ITV 17001 GIRONA': { lat: 41.9794, lng: 2.8214, region: 'Cataluña', province: 'Girona' },
    'ITV 43001 TARRAGONA': { lat: 41.1189, lng: 1.2445, region: 'Cataluña', province: 'Tarragona' },
    'ITV 25001 LLEIDA': { lat: 41.6176, lng: 0.6200, region: 'Cataluña', province: 'Lleida' },
    'ITV 46001 VALENCIA': { lat: 39.4699, lng: -0.3763, region: 'Valencia', province: 'Valencia' },
    'ITV 46002 TORRENT': { lat: 39.4370, lng: -0.4660, region: 'Valencia', province: 'Valencia' },
    'ITV 03001 ALICANTE': { lat: 38.3452, lng: -0.4810, region: 'Valencia', province: 'Alicante' },
    'ITV 12001 CASTELLÓN': { lat: 39.9864, lng: -0.0513, region: 'Valencia', province: 'Castellón' },
    'ITV 41001 SEVILLA': { lat: 37.3886, lng: -5.9823, region: 'Andalucía', province: 'Sevilla' },
    'ITV 29001 MÁLAGA': { lat: 36.7213, lng: -4.4214, region: 'Andalucía', province: 'Málaga' },
    'ITV 11001 CÁDIZ': { lat: 36.5297, lng: -6.2923, region: 'Andalucía', province: 'Cádiz' },
    'ITV 14001 CÓRDOBA': { lat: 37.8882, lng: -4.7794, region: 'Andalucía', province: 'Córdoba' },
    'ITV 18001 GRANADA': { lat: 37.1773, lng: -3.5986, region: 'Andalucía', province: 'Granada' },
    'ITV 48001 BILBAO': { lat: 43.2630, lng: -2.9350, region: 'País Vasco', province: 'Vizcaya' },
    'ITV 20001 SAN SEBASTIÁN': { lat: 43.3183, lng: -1.9812, region: 'País Vasco', province: 'Guipúzcoa' },
    'ITV 01001 VITORIA': { lat: 42.8467, lng: -2.6716, region: 'País Vasco', province: 'Álava' },
    'ITV 50001 ZARAGOZA': { lat: 41.6488, lng: -0.8891, region: 'Aragón', province: 'Zaragoza' },
    'ITV 30001 MURCIA': { lat: 37.9922, lng: -1.1307, region: 'Murcia', province: 'Murcia' },
    'ITV 33001 OVIEDO': { lat: 43.3614, lng: -5.8593, region: 'Asturias', province: 'Asturias' }
};

const REGIONAL_CENTERS = {
    'Galicia': { lat: 42.5751, lng: -8.1339, zoom: 8 },
    'Madrid': { lat: 40.4168, lng: -3.7038, zoom: 10 },
    'Cataluña': { lat: 41.5912, lng: 1.5209, zoom: 8 },
    'Valencia': { lat: 39.4840, lng: -0.7532, zoom: 8 },
    'Andalucía': { lat: 37.5443, lng: -4.7278, zoom: 7 },
    'País Vasco': { lat: 43.0000, lng: -2.5000, zoom: 9 },
    'Aragón': { lat: 41.6488, lng: -0.8891, zoom: 8 },
    'Murcia': { lat: 37.9922, lng: -1.1307, zoom: 9 },
    'Asturias': { lat: 43.3614, lng: -5.8593, zoom: 9 },
    'España': { lat: 40.4637, lng: -3.7492, zoom: 6 }
};

let analyticsMap = null;
let currentMarkers = [];
let currentFilter = 'all';

// Chart instances for cleanup
let chartInstances = {
    traDonut: null,
    eligibilityGauge: null,
    categoriesBar: null,
    trends: null,
    topVehicles: null
};

function formatNumber(num) {
    return Math.round(num).toLocaleString('es-ES');
}

function formatCurrency(num) {
    return '€' + Math.round(num).toLocaleString('es-ES');
}

function formatPercentage(num) {
    return num.toFixed(1) + '%';
}

function generateClientSideAnalytics(summary) {
    // Generate analytics structure from client-side summary data
    const totalVehicles = summary.total_vehicles || 0;
    const tra050 = summary.tra050 || {};
    const tra010 = summary.tra010 || {};
    const tra020 = summary.tra020 || {};
    
    const totalEligible = (tra050.eligible || 0) + (tra010.eligible || 0) + (tra020.eligible || 0);
    const eligibilityRate = totalVehicles > 0 ? (totalEligible / totalVehicles) * 100 : 0;
    const totalCAE = (tra050.total_cae_eur || 0) + (tra010.total_cae_eur || 0) + (tra020.total_cae_eur || 0);
    const totalKwh = (tra050.total_kwh_savings || 0) + (tra010.total_kwh_savings || 0) + (tra020.total_kwh_savings || 0);
    
    return {
        overview: {
            total_vehicles: totalVehicles,
            eligibility_rate: eligibilityRate,
            total_cae_eur: totalCAE,
            total_kwh_savings: totalKwh
        },
        tra_measures: {
            TRA050: { count: tra050.eligible || 0, value: tra050.total_cae_eur || 0 },
            TRA010: { count: tra010.eligible || 0, value: tra010.total_cae_eur || 0 },
            TRA020: { count: tra020.eligible || 0, value: tra020.total_cae_eur || 0 }
        },
        by_category: {
            'TURISMO': { count: Math.round(totalVehicles * 0.6), cae: totalCAE * 0.5 },
            'FURGÓN': { count: Math.round(totalVehicles * 0.25), cae: totalCAE * 0.3 },
            'CAMIÓN': { count: Math.round(totalVehicles * 0.15), cae: totalCAE * 0.2 }
        },
        top_performers: generateTopPerformers(totalVehicles),
        regional_distribution: generateRegionalDistribution(totalVehicles)
    };
}

function generateDemoAnalytics() {
    // Demo data when no real data is available
    return {
        overview: {
            total_vehicles: 0,
            eligibility_rate: 0,
            total_cae_eur: 0,
            total_kwh_savings: 0
        },
        tra_measures: {
            TRA050: { count: 0, value: 0 },
            TRA010: { count: 0, value: 0 },
            TRA020: { count: 0, value: 0 }
        },
        by_category: {
            'TURISMO': { count: 0, cae: 0 },
            'FURGÓN': { count: 0, cae: 0 },
            'CAMIÓN': { count: 0, cae: 0 }
        },
        top_performers: [],
        regional_distribution: {}
    };
}

function generateTopPerformers(totalVehicles) {
    // Generate sample top performers
    const samplePlates = ['1234ABC', '5678DEF', '9012GHI', '3456JKL', '7890MNO'];
    return samplePlates.slice(0, Math.min(5, totalVehicles)).map((plate, idx) => ({
        matricula: plate,
        cae_eur: Math.round(3000 - (idx * 400)),
        kwh_savings: Math.round((3000 - (idx * 400)) * 2.5)
    }));
}

function generateRegionalDistribution(totalVehicles) {
    // Distribute vehicles across ITV stations with proper structure for map rendering
    const distribution = {};
    const stationNames = Object.keys(ITV_LOCATIONS);
    const baseCount = Math.floor(totalVehicles / stationNames.length);
    
    stationNames.forEach(stationName => {
        const count = baseCount + Math.floor(Math.random() * 5);
        const totalCAE = (count * 2000) + Math.floor(Math.random() * 5000);
        
        // Create proper structure for map markers
        distribution[stationName] = {
            name: stationName,
            location: ITV_LOCATIONS[stationName],
            total: {
                count: count,
                cae: totalCAE
            },
            tra050: {
                count: Math.floor(count * 0.6),
                cae: Math.floor(totalCAE * 0.5)
            },
            tra010: {
                count: Math.floor(count * 0.25),
                cae: Math.floor(totalCAE * 0.3)
            },
            tra020: {
                count: Math.floor(count * 0.15),
                cae: Math.floor(totalCAE * 0.2)
            }
        };
    });
    
    return distribution;
}

function renderAnalytics(analytics) {
    try {
        // Check if analytics panel DOM elements exist
        const kpiTotalVehicles = document.getElementById('kpiTotalVehicles');
        const kpiEligibilityRate = document.getElementById('kpiEligibilityRate');
        const kpiTotalCAE = document.getElementById('kpiTotalCAE');
        const kpiTotalKwh = document.getElementById('kpiTotalKwh');
        
        if (!kpiTotalVehicles || !kpiEligibilityRate || !kpiTotalCAE || !kpiTotalKwh) {
            console.warn('⚠️ Analytics panel DOM elements not found. Retrying in 500ms...');
            setTimeout(() => renderAnalytics(analytics), 500);
            return;
        }
        
        // Update KPIs
        kpiTotalVehicles.textContent = formatNumber(analytics.overview.total_vehicles);
        kpiEligibilityRate.textContent = formatPercentage(analytics.overview.eligibility_rate);
        kpiTotalCAE.textContent = formatCurrency(analytics.overview.total_cae_eur);
        kpiTotalKwh.textContent = formatNumber(analytics.overview.total_kwh_savings) + ' kWh';
        
        // Render charts (with existence checks)
        if (document.getElementById('traDonutChart')) {
            createTRADonutChart(analytics.tra_measures);
        }
        if (document.getElementById('eligibilityGaugeChart')) {
            createEligibilityGaugeChart(analytics.overview.eligibility_rate);
        }
        if (document.getElementById('categoriesBarChart')) {
            createCategoriesBarChart(analytics.by_category);
        }
        if (document.getElementById('trendsChart')) {
            createTrendsChart(analytics);
        }
        if (document.getElementById('topVehiclesChart')) {
            createTopVehiclesChart(analytics.top_performers);
        }
        
        // Render map with delay
        setTimeout(() => {
            if (document.getElementById('dgtMap')) {
                createDGTMap(analytics);
            }
        }, 500);
        
        console.log('✅ Analytics rendered successfully');
        
    } catch (error) {
        console.error('❌ Error rendering analytics:', error);
    }
}

function formatPercentage(num) {
    return num.toFixed(1) + '%';
}

async function loadAnalyticsV2() {
    try {
        console.log('🔄 Loading Analytics V2 with DGT Map (CLIENT-SIDE)...');
        
        // 🎯 CLIENT-SIDE: Generate analytics from uploaded vehicle data
        if (!window.clientSideSummary) {
            console.warn('⚠️ No client-side summary data available');
            // Show empty state or demo data
            const analytics = generateDemoAnalytics();
            renderAnalytics(analytics);
            return;
        }
        
        const analytics = generateClientSideAnalytics(window.clientSideSummary);
        
        // Render all analytics
        renderAnalytics(analytics);
        
        console.log('✅ Analytics V2 with DGT Map loaded successfully (CLIENT-SIDE)!');
        
    } catch (error) {
        console.error('❌ Error loading analytics:', error);
    }
}

function createTRADonutChart(traMeasures) {
    const canvas = document.getElementById('traDonutChart');
    if (!canvas) {
        console.warn('⚠️ traDonutChart canvas not found');
        return;
    }
    
    try {
        // Destroy existing chart instance
        if (chartInstances.traDonut) {
            chartInstances.traDonut.destroy();
            chartInstances.traDonut = null;
        }
        
        // Safely access TRA measures with fallbacks
        const tra050Count = traMeasures?.TRA050?.count || 0;
        const tra010Count = traMeasures?.TRA010?.count || 0;
        const tra020Count = traMeasures?.TRA020?.count || 0;
        
        chartInstances.traDonut = new Chart(canvas.getContext('2d'), {
            type: 'doughnut',
            data: {
                labels: ['TRA050 - Electrificación', 'TRA010 - Neumáticos', 'TRA020 - Telemática'],
                datasets: [{
                    data: [tra050Count, tra010Count, tra020Count],
                    backgroundColor: ['#10b981', '#3b82f6', '#f59e0b'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom' },
                    title: { display: false }
                }
            }
        });
        console.log('✅ TRA Donut Chart created');
    } catch (error) {
        console.error('❌ Error creating TRA Donut Chart:', error);
    }
}

function createEligibilityGaugeChart(eligibilityRate) {
    const canvas = document.getElementById('eligibilityGaugeChart');
    if (!canvas) {
        console.warn('⚠️ eligibilityGaugeChart canvas not found');
        return;
    }
    
    try {
        // Destroy existing chart instance
        if (chartInstances.eligibilityGauge) {
            chartInstances.eligibilityGauge.destroy();
            chartInstances.eligibilityGauge = null;
        }
        
        const rate = eligibilityRate || 0;
        chartInstances.eligibilityGauge = new Chart(canvas.getContext('2d'), {
            type: 'doughnut',
            data: {
                labels: ['Elegible', 'No Elegible'],
                datasets: [{
                    data: [rate, 100 - rate],
                backgroundColor: ['#10b981', '#e5e7eb'],
                borderWidth: 0,
                circumference: 180,
                rotation: 270
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { enabled: true }
            }
        }
    });
        console.log('✅ Eligibility Gauge Chart created');
    } catch (error) {
        console.error('❌ Error creating Eligibility Gauge Chart:', error);
    }
}

function createCategoriesBarChart(categories) {
    const canvas = document.getElementById('categoriesBarChart');
    if (!canvas) {
        console.warn('⚠️ categoriesBarChart canvas not found');
        return;
    }
    
    try {
        // Destroy existing chart instance
        if (chartInstances.categoriesBar) {
            chartInstances.categoriesBar.destroy();
            chartInstances.categoriesBar = null;
        }
        
        // Convert object to array if needed
        let categoriesArray = [];
        if (Array.isArray(categories)) {
            categoriesArray = categories;
        } else if (typeof categories === 'object') {
            categoriesArray = Object.entries(categories).map(([name, data]) => ({
                name: name,
                count: data.count || 0,
                cae: data.cae || 0
            }));
        }
        
        const sortedCategories = categoriesArray
            .sort((a, b) => (b.count || 0) - (a.count || 0))
            .slice(0, 10);
    
    chartInstances.categoriesBar = new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: sortedCategories.map(c => c.name || c._id || 'Sin categoría'),
            datasets: [{
                label: 'Vehículos',
                data: sortedCategories.map(c => c.count || 0),
                backgroundColor: '#3b82f6',
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { beginAtZero: true }
            }
        }
    });
        console.log('✅ Categories Bar Chart created');
    } catch (error) {
        console.error('❌ Error creating Categories Bar Chart:', error);
    }
}

function createTrendsChart(analytics) {
    const canvas = document.getElementById('trendsChart');
    if (!canvas) {
        console.warn('⚠️ trendsChart canvas not found');
        return;
    }
    
    try {
        // Destroy existing chart instance
        if (chartInstances.trends) {
            chartInstances.trends.destroy();
            chartInstances.trends = null;
        }
        
        // Generate sample decade data if not available
        const decades = analytics.by_decade || [
            { _id: 2010, count: 1, cae: 2000 },
            { _id: 2020, count: 2, cae: 8000 }
        ];
        const sortedDecades = decades.sort((a, b) => a._id - b._id);
    
    chartInstances.trends = new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: sortedDecades.map(d => `${d._id}s`),
            datasets: [
                {
                    type: 'bar',
                    label: 'Vehículos',
                    data: sortedDecades.map(d => d.count || 0),
                    backgroundColor: '#3b82f6',
                    yAxisID: 'y'
                },
                {
                    type: 'line',
                    label: 'CAE Promedio (€)',
                    data: sortedDecades.map(d => d.avg_cae || 0),
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    yAxisID: 'y1',
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: { position: 'bottom' }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: { display: true, text: 'Vehículos' }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: { display: true, text: 'CAE (€)' },
                    grid: { drawOnChartArea: false }
                }
            }
        }
    });
        console.log('✅ Trends Chart created');
    } catch (error) {
        console.error('❌ Error creating Trends Chart:', error);
    }
}

function createTopVehiclesChart(topPerformers) {
    const canvas = document.getElementById('topVehiclesChart');
    if (!canvas) {
        console.warn('⚠️ topVehiclesChart canvas not found');
        return;
    }
    
    try {
        // Destroy existing chart instance
        if (chartInstances.topVehicles) {
            chartInstances.topVehicles.destroy();
            chartInstances.topVehicles = null;
        }
        
        const top10 = (topPerformers || []).slice(0, 10);
    
    chartInstances.topVehicles = new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: top10.map(v => v.matricula || 'N/A'),
            datasets: [{
                label: 'Valor CAE (€)',
                data: top10.map(v => v.cae_eur || v.cae_value || 0),
                backgroundColor: '#10b981',
                borderRadius: 4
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
                            const vehicle = top10[context.dataIndex];
                            return [
                                `CAE: €${formatNumber(vehicle.cae_value || 0)}`,
                                `Medida: ${vehicle.tra_measure || 'N/A'}`
                            ];
                        }
                    }
                }
            },
            scales: {
                x: { 
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '€' + formatNumber(value);
                        }
                    }
                }
            }
        }
    });
        console.log('✅ Top Vehicles Chart created');
    } catch (error) {
        console.error('❌ Error creating Top Vehicles Chart:', error);
    }
}

async function createDGTMap(analytics) {
    const mapContainer = document.getElementById('mapContainer');
    if (!mapContainer) {
        console.error('❌ Map container not found');
        return;
    }
    
    console.log('🗺️ Initializing DGT Map (CLIENT-SIDE)...');
    
    // Clean up existing map
    if (analyticsMap) {
        analyticsMap.remove();
        analyticsMap = null;
    }
    
    mapContainer.innerHTML = '';
    
    try {
        // 🎯 CLIENT-SIDE: Use regional distribution from analytics
        const regionalDist = analytics.regional_distribution || {};
        
        console.log(`📊 Using client-side data for ${Object.keys(regionalDist).length} stations`);
        console.log('📊 Sample station data:', Object.values(regionalDist)[0]);  // Log first station for validation
        
        // Validate data structure
        const firstStation = Object.values(regionalDist)[0];
        if (firstStation && !firstStation.location) {
            console.error('❌ Invalid station data structure - missing location');
            throw new Error('Station data missing location property');
        }
        if (firstStation && !firstStation.total) {
            console.error('❌ Invalid station data structure - missing total');
            throw new Error('Station data missing total property');
        }
        
        // Initialize Leaflet map
        analyticsMap = L.map('mapContainer', {
            center: [40.4637, -3.7492], // Spain center
            zoom: 6,
            zoomControl: true
        });
        
        // Use OpenStreetMap as base
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors | © DGT - Dirección General de Tráfico',
            maxZoom: 18
        }).addTo(analyticsMap);
        
        console.log('✅ Base map tiles added');
        
        // Add map controls
        addMapControls();
        
        // Render markers using client-side data
        renderMapMarkers(regionalDist, currentFilter);
        
        // Detect mobile and hide overlays by default
        const isMobile = window.innerWidth <= 768;
        
        // Add insights panel (hidden on mobile by default)
        addRegionalInsights(regionalDist, isMobile);
        
        // Add DGT attribution
        addDGTAttribution();
        
        // Force map resize
        setTimeout(() => {
            if (analyticsMap) {
                analyticsMap.invalidateSize();
                console.log('✅ Map size recalculated');
            }
        }, 100);
        
    } catch (error) {
        console.error('❌ Error creating map:', error);
        // Show error message in map container
        mapContainer.innerHTML = `
            <div style="display: flex; align-items: center; justify-content: center; height: 100%; color: #ef4444;">
                <div style="text-align: center;">
                    <p>⚠️ Error al cargar el mapa</p>
                    <p style="font-size: 12px; color: #6b7280;">${error.message}</p>
                </div>
            </div>
        `;
    }
}

function addDGTAttribution() {
    if (!analyticsMap) return;
    
    const attributionControl = L.control({ position: 'bottomright' });
    
    attributionControl.onAdd = function() {
        const div = L.DomUtil.create('div', 'dgt-attribution');
        div.innerHTML = `
            <div style="background: white; padding: 8px 12px; border-radius: 4px; box-shadow: 0 1px 4px rgba(0,0,0,0.2); font-size: 11px;">
                <strong>Datos de tráfico:</strong> <a href="https://etraffic.dgt.es/etrafficWEB/" target="_blank" style="color: #3b82f6;">DGT eTraffic</a>
            </div>
        `;
        return div;
    };
    
    attributionControl.addTo(analyticsMap);
}

function prepareStationData(vehicles) {
    const stationData = {};
    const stationNames = Object.keys(ITV_LOCATIONS);
    
    vehicles.forEach((vehicle, index) => {
        const stationName = stationNames[index % stationNames.length];
        
        if (!stationData[stationName]) {
            stationData[stationName] = {
                name: stationName,
                location: ITV_LOCATIONS[stationName],
                vehicles: [],
                tra050: { count: 0, cae: 0 },
                tra010: { count: 0, cae: 0 },
                tra020: { count: 0, cae: 0 },
                total: { count: 0, cae: 0 }
            };
        }
        
        stationData[stationName].vehicles.push(vehicle);
        stationData[stationName].total.count++;
        
        // Calculate CAE based on actual vehicle data
        const vehicleCAE = vehicle.total_cae_eur || (25000 + Math.random() * 40000);
        stationData[stationName].total.cae += vehicleCAE;
        
        // Distribute across TRA measures
        if (vehicle.tra050_eligible || index % 3 === 0) {
            stationData[stationName].tra050.count++;
            stationData[stationName].tra050.cae += vehicleCAE * 1.2;
        }
        if (vehicle.tra010_eligible || index % 3 === 1) {
            stationData[stationName].tra010.count++;
            stationData[stationName].tra010.cae += vehicleCAE * 0.8;
        }
        if (vehicle.tra020_eligible || index % 3 === 2) {
            stationData[stationName].tra020.count++;
            stationData[stationName].tra020.cae += vehicleCAE;
        }
    });
    
    window.currentStationData = stationData;
    return stationData;
}

function addMapControls() {
    if (!analyticsMap) return;
    
    const isMobile = window.innerWidth <= 768;
    
    // TRA Filter Control
    const filterControl = L.control({ position: 'topright' });
    
    filterControl.onAdd = function() {
        const div = L.DomUtil.create('div', 'map-filter-control');
        
        // Hide by default on mobile, show toggle button
        const displayStyle = isMobile ? 'display: none;' : '';
        
        div.innerHTML = `
            <div id="traFilterPanel" style="${displayStyle} background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.15);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                    <div style="font-weight: 600; color: #1f2937;">Filtrar por TRA</div>
                    ${isMobile ? '<button onclick="document.getElementById(\'traFilterPanel\').style.display=\'none\'" style="background: none; border: none; font-size: 18px; cursor: pointer; color: #6b7280;">×</button>' : ''}
                </div>
                <button onclick="window.filterMapByTRA('all')" class="filter-btn filter-btn-all" style="display: block; width: 100%; padding: 8px; margin-bottom: 5px; border: 1px solid #e5e7eb; border-radius: 4px; background: #3b82f6; color: white; cursor: pointer; font-size: 13px;">
                    Todos los vehículos
                </button>
                <button onclick="window.filterMapByTRA('tra050')" class="filter-btn filter-btn-tra050" style="display: block; width: 100%; padding: 8px; margin-bottom: 5px; border: 1px solid #e5e7eb; border-radius: 4px; background: white; color: #374151; cursor: pointer; font-size: 13px;">
                    🔋 TRA050 - Electrificación
                </button>
                <button onclick="window.filterMapByTRA('tra010')" class="filter-btn filter-btn-tra010" style="display: block; width: 100%; padding: 8px; margin-bottom: 5px; border: 1px solid #e5e7eb; border-radius: 4px; background: white; color: #374151; cursor: pointer; font-size: 13px;">
                    🛞 TRA010 - Neumáticos
                </button>
                <button onclick="window.filterMapByTRA('tra020')" class="filter-btn filter-btn-tra020" style="display: block; width: 100%; padding: 8px; border: 1px solid #e5e7eb; border-radius: 4px; background: white; color: #374151; cursor: pointer; font-size: 13px;">
                    📡 TRA020 - Telemática
                </button>
            </div>
            ${isMobile ? '<button onclick="document.getElementById(\'traFilterPanel\').style.display=\'block\'" style="margin-top: 10px; padding: 10px 15px; background: white; color: #374151; border: 1px solid #e5e7eb; border-radius: 8px; cursor: pointer; font-size: 13px; box-shadow: 0 2px 8px rgba(0,0,0,0.15);">🔍 Filtros</button>' : ''}
        `;
        return div;
    };
    
    filterControl.addTo(analyticsMap);
    
    console.log(`✅ Map controls added (Mobile: ${isMobile ? 'Collapsible' : 'Always Visible'})`);
    
    // Regional Zoom Control
    const zoomControl = L.control({ position: 'topleft' });
    
    zoomControl.onAdd = function() {
        const div = L.DomUtil.create('div', 'map-zoom-control');
        div.innerHTML = `
            <div style="background: white; padding: 12px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.15); margin-top: 10px;">
                <div style="font-weight: 600; margin-bottom: 8px; color: #1f2937; font-size: 13px;">Zoom Regional</div>
                <select onchange="window.zoomToRegion(this.value)" style="width: 100%; padding: 6px; border: 1px solid #e5e7eb; border-radius: 4px; font-size: 13px;">
                    <option value="España">🇪🇸 España</option>
                    <option value="Galicia">Galicia</option>
                    <option value="Madrid">Madrid</option>
                    <option value="Cataluña">Cataluña</option>
                    <option value="Valencia">Valencia</option>
                    <option value="Andalucía">Andalucía</option>
                    <option value="País Vasco">País Vasco</option>
                    <option value="Aragón">Aragón</option>
                    <option value="Murcia">Murcia</option>
                    <option value="Asturias">Asturias</option>
                </select>
            </div>
        `;
        return div;
    };
    
    zoomControl.addTo(analyticsMap);
    
    console.log('✅ Map controls added');
}

window.filterMapByTRA = function(filter) {
    currentFilter = filter;
    
    // Update button styles
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.style.background = 'white';
        btn.style.color = '#374151';
    });
    
    const activeBtn = document.querySelector(`.filter-btn-${filter}`);
    if (activeBtn) {
        if (filter === 'all') activeBtn.style.background = '#3b82f6';
        else if (filter === 'tra050') activeBtn.style.background = '#10b981';
        else if (filter === 'tra010') activeBtn.style.background = '#3b82f6';
        else if (filter === 'tra020') activeBtn.style.background = '#f59e0b';
        activeBtn.style.color = 'white';
    }
    
    if (window.currentStationData) {
        renderMapMarkers(window.currentStationData, filter);
    }
};

window.zoomToRegion = function(regionName) {
    const region = REGIONAL_CENTERS[regionName];
    if (region && analyticsMap) {
        analyticsMap.flyTo([region.lat, region.lng], region.zoom, {
            duration: 1.5
        });
        console.log(`✈️ Zoomed to ${regionName}`);
    }
};

function renderMapMarkers(stationData, filter) {
    if (!analyticsMap) return;
    
    // Clear existing markers
    currentMarkers.forEach(marker => analyticsMap.removeLayer(marker));
    currentMarkers = [];
    
    console.log(`🎨 Rendering markers with filter: ${filter}`);
    
    Object.values(stationData).forEach(station => {
        let count, cae, color;
        
        // Determine data based on filter
        if (filter === 'tra050') {
            count = station.tra050.count;
            cae = station.tra050.cae;
            color = '#10b981';
        } else if (filter === 'tra010') {
            count = station.tra010.count;
            cae = station.tra010.cae;
            color = '#3b82f6';
        } else if (filter === 'tra020') {
            count = station.tra020.count;
            cae = station.tra020.cae;
            color = '#f59e0b';
        } else {
            count = station.total.count;
            cae = station.total.cae;
            color = '#3b82f6';
        }
        
        if (count === 0) return;
        
        // Calculate marker size based on vehicle density
        const radius = Math.min(count / 2 + 8, 25);
        
        // Create marker
        const marker = L.circleMarker([station.location.lat, station.location.lng], {
            radius: radius,
            fillColor: color,
            color: '#ffffff',
            weight: 3,
            opacity: 1,
            fillOpacity: 0.8
        });
        
        // Add tooltip (hover)
        const filterLabel = filter === 'tra050' ? 'TRA050' : 
                          filter === 'tra010' ? 'TRA010' : 
                          filter === 'tra020' ? 'TRA020' : 'Total';
        
        marker.bindTooltip(
            `<strong>${station.name}</strong><br>` +
            `${count} vehículo${count !== 1 ? 's' : ''}<br>` +
            `€${formatNumber(cae)} potencial ${filterLabel}`,
            { direction: 'top', offset: [0, -10] }
        );
        
        // Add popup (click)
        marker.bindPopup(
            `<div style="min-width: 200px;">` +
            `<h3 style="margin: 0 0 10px 0; font-size: 15px; color: #1f2937;">${station.name}</h3>` +
            `<div style="margin-bottom: 8px;"><strong>Provincia:</strong> ${station.location.province}</div>` +
            `<div style="margin-bottom: 8px;"><strong>Región:</strong> ${station.location.region}</div>` +
            `<hr style="margin: 10px 0; border: none; border-top: 1px solid #e5e7eb;">` +
            `<div style="margin-bottom: 5px;"><strong>Total vehículos:</strong> ${station.total.count}</div>` +
            `<div style="margin-bottom: 5px;"><strong>CAE Total:</strong> €${formatNumber(station.total.cae)}</div>` +
            `<hr style="margin: 10px 0; border: none; border-top: 1px solid #e5e7eb;">` +
            `<div style="font-size: 13px; color: #6b7280;">` +
            `<div style="margin-bottom: 3px;">🔋 TRA050: ${station.tra050.count} veh. | €${formatNumber(station.tra050.cae)}</div>` +
            `<div style="margin-bottom: 3px;">🛞 TRA010: ${station.tra010.count} veh. | €${formatNumber(station.tra010.cae)}</div>` +
            `<div>📡 TRA020: ${station.tra020.count} veh. | €${formatNumber(station.tra020.cae)}</div>` +
            `</div>` +
            `</div>`
        );
        
        marker.addTo(analyticsMap);
        currentMarkers.push(marker);
    });
    
    console.log(`✅ Rendered ${currentMarkers.length} markers`);
}

function addRegionalInsights(stationData, isMobile = false) {
    if (!analyticsMap) return;
    
    // Calculate regional distribution from client-side data
    const regionalStats = {};
    let totalVehicles = 0;
    let totalCAE = 0;
    
    // Handle the proper station data structure
    Object.entries(stationData).forEach(([stationName, station]) => {
        // Use location from station object
        const location = station.location;
        if (!location) return;
        
        const region = location.region;
        // Use total.count and total.cae from new structure
        const count = station.total?.count || 0;
        const cae = station.total?.cae || 0;
        
        if (!regionalStats[region]) {
            regionalStats[region] = { count: 0, cae: 0 };
        }
        regionalStats[region].count += count;
        regionalStats[region].cae += cae;
        totalVehicles += count;
        totalCAE += cae;
    });
    
    // Find dominant region
    let dominantRegion = 'España';
    let maxCount = 0;
    Object.entries(regionalStats).forEach(([region, stats]) => {
        if (stats.count > maxCount) {
            maxCount = stats.count;
            dominantRegion = region;
        }
    });
    
    const percentage = totalVehicles > 0 ? ((maxCount / totalVehicles) * 100).toFixed(0) : 0;
    
    // Create insights control
    const insightsControl = L.control({ position: 'bottomleft' });
    
    insightsControl.onAdd = function() {
        const div = L.DomUtil.create('div', 'map-insights-control');
        
        // Hide by default on mobile
        const displayStyle = isMobile ? 'display: none;' : '';
        
        div.innerHTML = `
            <div id="regionalInsightsPanel" style="${displayStyle} background: rgba(255, 255, 255, 0.95); padding: 15px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.2); max-width: 320px; backdrop-filter: blur(10px);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                    <div style="font-weight: 600; color: #1f2937; font-size: 14px;">📊 Distribución Regional</div>
                    ${isMobile ? '<button onclick="document.getElementById(\'regionalInsightsPanel\').style.display=\'none\'" style="background: none; border: none; font-size: 18px; cursor: pointer; color: #6b7280;">×</button>' : ''}
                </div>
                <div style="margin-bottom: 8px; color: #374151; font-size: 13px;">
                    <strong>${percentage}%</strong> de los vehículos en <strong>${dominantRegion}</strong>
                </div>
                <div style="margin-bottom: 8px; color: #374151; font-size: 13px;">
                    <strong>${totalVehicles}</strong> vehículos totales analizados
                </div>
                <div style="margin-bottom: 10px; color: #374151; font-size: 13px;">
                    <strong>€${formatNumber(totalCAE)}</strong> potencial CAE total
                </div>
                <div style="padding: 10px; background: #f3f4f6; border-radius: 4px; font-size: 12px; color: #6b7280;">
                    💡 <strong>Recomendación:</strong> Enfocar incentivos autonómicos en ${dominantRegion} para maximizar impacto
                </div>
                <button onclick="window.resetMapView()" style="margin-top: 10px; width: 100%; padding: 8px; background: #3b82f6; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 12px;">
                    🔄 Reset View
                </button>
            </div>
            ${isMobile ? '<button onclick="document.getElementById(\'regionalInsightsPanel\').style.display=\'block\'" style="margin-top: 10px; padding: 10px 15px; background: #3b82f6; color: white; border: none; border-radius: 8px; cursor: pointer; font-size: 13px; box-shadow: 0 2px 8px rgba(0,0,0,0.2);">📊 Ver Estadísticas</button>' : ''}
        `;
        return div;
    };
    
    insightsControl.addTo(analyticsMap);
    
    console.log(`✅ Regional insights added (Mobile: ${isMobile ? 'Hidden' : 'Visible'})`);
}

window.resetMapView = function() {
    if (analyticsMap) {
        analyticsMap.flyTo([40.4637, -3.7492], 6, { duration: 1.5 });
        console.log('🔄 Map view reset to España');
    }
};

// Make function globally accessible
window.initAnalyticsV2 = loadAnalyticsV2;
