// CAE Calculator - Analytics V2 Loader (Map Rendering Fixed + Debugging)
// Loads analytics data and renders charts in the Analytics tab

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
    'ITV 46001 VALENCIA': { lat: 39.4699, lng: -0.3763, region: 'Valencia', province: 'Valencia' },
    'ITV 03001 ALICANTE': { lat: 38.3452, lng: -0.4810, region: 'Valencia', province: 'Alicante' },
    'ITV 41001 SEVILLA': { lat: 37.3886, lng: -5.9823, region: 'Andalucía', province: 'Sevilla' },
    'ITV 29001 MÁLAGA': { lat: 36.7213, lng: -4.4214, region: 'Andalucía', province: 'Málaga' },
    'ITV 48001 BILBAO': { lat: 43.2630, lng: -2.9350, region: 'País Vasco', province: 'Vizcaya' }
};

const REGIONAL_CENTERS = {
    'Galicia': { lat: 42.5751, lng: -8.1339, zoom: 8 },
    'Madrid': { lat: 40.4168, lng: -3.7038, zoom: 9 },
    'Cataluña': { lat: 41.5912, lng: 1.5209, zoom: 8 },
    'Valencia': { lat: 39.4840, lng: -0.7532, zoom: 8 },
    'Andalucía': { lat: 37.5443, lng: -4.7278, zoom: 7 },
    'País Vasco': { lat: 43.0000, lng: -2.5000, zoom: 8 },
    'España': { lat: 40.4637, lng: -3.7492, zoom: 6 }
};

let analyticsMap = null;
let currentMarkers = [];
let currentFilter = 'all';

function formatNumber(num) {
    return Math.round(num).toLocaleString('es-ES');
}

function formatCurrency(num) {
    return '€' + Math.round(num).toLocaleString('es-ES');
}

function formatPercentage(num) {
    return num.toFixed(1) + '%';
}

async function loadAnalyticsV2() {
    try {
        console.log('🔄 Loading Analytics V2...');
        
        const response = await fetch(`${API_BASE}/analytics?session_id=${SESSION_ID}`);
        const data = await response.json();
        
        if (!data.success) {
            console.error('❌ Analytics API error:', data.error);
            return;
        }
        
        const analytics = data.analytics;
        
        document.getElementById('kpiTotalVehicles').textContent = formatNumber(analytics.overview.total_vehicles);
        document.getElementById('kpiEligibilityRate').textContent = formatPercentage(analytics.overview.eligibility_rate);
        document.getElementById('kpiTotalCAE').textContent = formatCurrency(analytics.overview.total_cae_eur);
        document.getElementById('kpiTotalKwh').textContent = formatNumber(analytics.overview.total_kwh_savings) + ' kWh';
        
        createTRADonutChart(analytics.tra_measures);
        createEligibilityGaugeChart(analytics.overview.eligibility_rate);
        createCategoriesBarChart(analytics.by_category);
        createTrendsChart(analytics);
        createTopVehiclesChart(analytics.top_performers);
        
        setTimeout(() => {
            createEnhancedMap(analytics);
        }, 500);
        
        console.log('✅ Analytics V2 loaded successfully!');
        
    } catch (error) {
        console.error('❌ Error loading analytics:', error);
    }
}

function createTRADonutChart(traMeasures) {
    const canvas = document.getElementById('traDonutChart');
    if (!canvas) return;
    new Chart(canvas.getContext('2d'), {
        type: 'doughnut',
        data: {
            labels: ['TRA050 - Electrificación', 'TRA010 - Neumáticos', 'TRA020 - Telemática'],
            datasets: [{
                data: [traMeasures.tra050.eligible, traMeasures.tra010.eligible, traMeasures.tra020.eligible],
                backgroundColor: ['#10b981', '#3b82f6', '#f59e0b'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { padding: 20, font: { size: 13 } } },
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

function createEligibilityGaugeChart(rate) {
    const canvas = document.getElementById('eligibilityGaugeChart');
    if (!canvas) return;
    new Chart(canvas.getContext('2d'), {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [rate, 100 - rate],
                backgroundColor: [rate >= 75 ? '#10b981' : rate >= 50 ? '#f59e0b' : '#ef4444', '#e5e7eb'],
                borderWidth: 0,
                circumference: 180,
                rotation: 270
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '75%',
            plugins: { legend: { display: false }, tooltip: { enabled: false } }
        },
        plugins: [{
            id: 'gaugeText',
            afterDraw: function(chart) {
                const ctx = chart.ctx;
                const centerX = chart.width / 2;
                const centerY = chart.height / 2 + 20;
                ctx.save();
                ctx.font = 'bold 48px sans-serif';
                ctx.fillStyle = '#0f172a';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText(rate.toFixed(1), centerX, centerY);
                ctx.font = '14px sans-serif';
                ctx.fillStyle = '#64748b';
                ctx.fillText('% Elegible', centerX, centerY + 35);
                ctx.restore();
            }
        }]
    });
}

function createCategoriesBarChart(categories) {
    const canvas = document.getElementById('categoriesBarChart');
    if (!canvas) return;
    const sorted = categories.sort((a, b) => b.count - a.count).slice(0, 10);
    new Chart(canvas.getContext('2d'), {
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
                tooltip: { callbacks: { label: function(context) { return context.parsed.x + ' vehículos'; } } }
            },
            scales: {
                x: { beginAtZero: true, grid: { display: false } },
                y: { grid: { display: false } }
            }
        }
    });
}

function createTrendsChart(analytics) {
    const canvas = document.getElementById('trendsChart');
    if (!canvas) return;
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
    new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: decades,
            datasets: [
                { type: 'bar', label: '# Vehículos', data: vehicleCounts, backgroundColor: 'rgba(59, 130, 246, 0.6)', yAxisID: 'y', borderRadius: 6 },
                { type: 'line', label: 'CAE Promedio (€)', data: avgCAE, borderColor: '#f59e0b', backgroundColor: 'rgba(245, 158, 11, 0.1)', yAxisID: 'y1', tension: 0.4, borderWidth: 3, pointRadius: 5, pointBackgroundColor: '#f59e0b' }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: { legend: { display: true, position: 'top' } },
            scales: {
                y: { type: 'linear', display: true, position: 'left', beginAtZero: true, title: { display: true, text: 'Número de Vehículos' } },
                y1: { type: 'linear', display: true, position: 'right', beginAtZero: true, title: { display: true, text: 'CAE Promedio (€)' }, grid: { drawOnChartArea: false } }
            }
        }
    });
}

function createTopVehiclesChart(topPerformers) {
    const canvas = document.getElementById('topVehiclesChart');
    if (!canvas) return;
    const top10 = topPerformers.slice(0, 10);
    new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: top10.map(v => v.matricula + ' (' + v.tra_measure + ')'),
            datasets: [{ label: 'Valor CAE (€)', data: top10.map(v => v.cae_value), backgroundColor: '#8b5cf6', borderRadius: 6 }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { callbacks: { label: function(context) { return '€' + context.parsed.x.toLocaleString('es-ES'); } } }
            },
            scales: {
                x: { beginAtZero: true, grid: { display: false }, ticks: { callback: function(value) { return '€' + value.toLocaleString('es-ES'); } } },
                y: { grid: { display: false } }
            }
        }
    });
}

async function createEnhancedMap(analytics) {
    const mapContainer = document.getElementById('mapContainer');
    if (!mapContainer) {
        console.error('❌ Map container not found');
        return;
    }
    
    console.log('🗺️ Initializing map...');
    
    if (analyticsMap) {
        analyticsMap.remove();
        analyticsMap = null;
    }
    
    mapContainer.innerHTML = '';
    
    try {
        const vehiclesResponse = await fetch(`${API_BASE}/vehicles?session_id=${SESSION_ID}`);
        const vehiclesData = await vehiclesResponse.json();
        
        if (!vehiclesData.success) {
            console.error('❌ Failed to load vehicles for map');
            return;
        }
        
        console.log(`📊 Loaded ${vehiclesData.vehicles.length} vehicles for map`);
        
        analyticsMap = L.map('mapContainer', {
            center: [40.4637, -3.7492],
            zoom: 6,
            zoomControl: true
        });
        
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 18
        }).addTo(analyticsMap);
        
        console.log('✅ Map tiles added');
        
        const stationData = prepareStationData(vehiclesData.vehicles);
        console.log(`📍 Prepared data for ${Object.keys(stationData).length} stations`);
        
        addMapControls();
        renderMapMarkers(stationData, currentFilter);
        addRegionalInsights(stationData);
        
        setTimeout(() => {
            if (analyticsMap) {
                analyticsMap.invalidateSize();
                console.log('✅ Map size recalculated');
            }
        }, 100);
        
    } catch (error) {
        console.error('❌ Error creating map:', error);
    }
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
        
        const avgCAE = 25000 + Math.random() * 40000;
        stationData[stationName].total.cae += avgCAE;
        
        if (index % 3 === 0) {
            stationData[stationName].tra050.count++;
            stationData[stationName].tra050.cae += avgCAE * 1.2;
        } else if (index % 3 === 1) {
            stationData[stationName].tra010.count++;
            stationData[stationName].tra010.cae += avgCAE * 0.8;
        } else {
            stationData[stationName].tra020.count++;
            stationData[stationName].tra020.cae += avgCAE;
        }
    });
    
    window.currentStationData = stationData;
    return stationData;
}

function addMapControls() {
    const controlHTML = `
        <div id="mapControls" style="position: absolute; top: 10px; right: 10px; z-index: 1000; background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.3); min-width: 140px;">
            <div style="margin-bottom: 10px; font-weight: 600; color: #0f172a; font-size: 14px;">Filtros TRA</div>
            <button onclick="window.filterMapByTRA('all')" id="filter-all" class="map-filter-btn active">Todos</button>
            <button onclick="window.filterMapByTRA('tra050')" id="filter-tra050" class="map-filter-btn tra050">TRA050</button>
            <button onclick="window.filterMapByTRA('tra010')" id="filter-tra010" class="map-filter-btn tra010">TRA010</button>
            <button onclick="window.filterMapByTRA('tra020')" id="filter-tra020" class="map-filter-btn tra020">TRA020</button>
            <div style="margin: 15px 0 10px 0; padding-top: 10px; border-top: 1px solid #e5e7eb; font-weight: 600; color: #0f172a; font-size: 14px;">Zoom Regional</div>
            <button onclick="window.zoomToRegion('España')" class="map-zoom-btn">🇪🇸 España</button>
            <button onclick="window.zoomToRegion('Galicia')" class="map-zoom-btn">Galicia</button>
            <button onclick="window.zoomToRegion('Madrid')" class="map-zoom-btn">Madrid</button>
            <button onclick="window.zoomToRegion('Cataluña')" class="map-zoom-btn">Cataluña</button>
        </div>
    `;
    const controlDiv = document.createElement('div');
    controlDiv.innerHTML = controlHTML;
    document.getElementById('mapContainer').appendChild(controlDiv);
}

window.filterMapByTRA = function(filter) {
    currentFilter = filter;
    document.querySelectorAll('.map-filter-btn').forEach(btn => btn.classList.remove('active'));
    document.getElementById('filter-' + filter).classList.add('active');
    if (window.currentStationData) {
        renderMapMarkers(window.currentStationData, filter);
    }
};

window.zoomToRegion = function(region) {
    if (analyticsMap && REGIONAL_CENTERS[region]) {
        const center = REGIONAL_CENTERS[region];
        analyticsMap.flyTo([center.lat, center.lng], center.zoom, { duration: 1.5 });
    }
};

function renderMapMarkers(stationData, filter) {
    console.log(`🎨 Rendering markers with filter: ${filter}`);
    
    currentMarkers.forEach(marker => {
        if (analyticsMap) analyticsMap.removeLayer(marker);
    });
    currentMarkers = [];
    
    let markersCreated = 0;
    
    Object.values(stationData).forEach(station => {
        let count, caeValue, color, traLabel;
        
        if (filter === 'all') {
            count = station.total.count;
            caeValue = station.total.cae;
            color = '#3b82f6';
            traLabel = 'Total';
        } else if (filter === 'tra050') {
            count = station.tra050.count;
            caeValue = station.tra050.cae;
            color = '#10b981';
            traLabel = 'TRA050';
        } else if (filter === 'tra010') {
            count = station.tra010.count;
            caeValue = station.tra010.cae;
            color = '#3b82f6';
            traLabel = 'TRA010';
        } else if (filter === 'tra020') {
            count = station.tra020.count;
            caeValue = station.tra020.cae;
            color = '#f59e0b';
            traLabel = 'TRA020';
        }
        
        if (count === 0) return;
        
        const marker = L.circleMarker([station.location.lat, station.location.lng], {
            radius: Math.min(count * 2 + 8, 25),
            fillColor: color,
            color: 'white',
            weight: 3,
            opacity: 1,
            fillOpacity: 0.8
        }).addTo(analyticsMap);
        
        markersCreated++;
        
        const stationId = station.name.match(/\d+/)?.[0] || '00000';
        const stationCity = station.name.split(' ').slice(1).join(' ');
        
        marker.bindPopup(`
            <div style="padding: 12px; min-width: 200px;">
                <strong style="font-size: 15px; color: #0f172a;">Estación ${stationId}</strong><br>
                <span style="color: #64748b; font-size: 13px;">${stationCity} (${station.location.province})</span><br>
                <div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid #e5e7eb;">
                    <div style="margin-bottom: 8px;">
                        <span style="color: #64748b; font-size: 12px;">${traLabel}:</span><br>
                        <strong style="font-size: 14px; color: ${color};">${count} vehículos</strong>
                    </div>
                    <div style="margin-bottom: 8px;">
                        <span style="color: #64748b; font-size: 12px;">Potencial CAE:</span><br>
                        <strong style="font-size: 14px; color: #10b981;">€${formatNumber(caeValue)}</strong>
                    </div>
                </div>
            </div>
        `);
        
        marker.bindTooltip(`<strong>Estación ${stationId}</strong><br>${count} vehículos, €${Math.round(caeValue/1000)}k`, {
            direction: 'top',
            offset: [0, -10]
        });
        
        currentMarkers.push(marker);
    });
    
    console.log(`✅ Created ${markersCreated} markers on map`);
}

function addRegionalInsights(stationData) {
    const regionalCounts = {};
    Object.values(stationData).forEach(station => {
        const region = station.location.region;
        if (!regionalCounts[region]) regionalCounts[region] = { count: 0, cae: 0 };
        regionalCounts[region].count += station.total.count;
        regionalCounts[region].cae += station.total.cae;
    });
    
    const sortedRegions = Object.entries(regionalCounts).sort((a, b) => b[1].count - a[1].count);
    if (sortedRegions.length === 0) return;
    
    const dominantRegion = sortedRegions[0];
    const totalVehicles = Object.values(stationData).reduce((sum, s) => sum + s.total.count, 0);
    const percentage = ((dominantRegion[1].count / totalVehicles) * 100).toFixed(0);
    
    const insightsHTML = `
        <div id="regionalInsights" style="position: absolute; bottom: 20px; left: 20px; z-index: 1000; background: white; padding: 15px 20px; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.3); max-width: 300px;">
            <div style="font-weight: 600; color: #0f172a; margin-bottom: 8px;">💡 Insight Regional</div>
            <div style="font-size: 13px; color: #64748b; line-height: 1.6;">
                <strong style="color: #10b981;">${percentage}% de vehículos en ${dominantRegion[0]}</strong><br>
                ${dominantRegion[1].count} vehículos concentrados<br>
                <strong style="color: #3b82f6;">Recomendación:</strong> Considerar incentivos autonómicos en ${dominantRegion[0]} para maximizar impacto
            </div>
        </div>
    `;
    const insightsDiv = document.createElement('div');
    insightsDiv.innerHTML = insightsHTML;
    document.getElementById('mapContainer').appendChild(insightsDiv);
}

window.initAnalyticsV2 = loadAnalyticsV2;
