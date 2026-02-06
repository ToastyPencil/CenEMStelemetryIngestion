const API_URL = 'http://localhost:8000';
let energyChart = null;

async function fetchBuildings() {
    const response = await fetch(`${API_URL}/buildings`);
    const buildings = await response.json();
    const list = document.getElementById('building-list');
    list.innerHTML = '';
    buildings.forEach(b => {
        const li = document.createElement('li');
        li.textContent = b.name;
        li.onclick = () => loadBuildingData(b.id, b.name);
        list.appendChild(li);
    });
}

async function loadBuildingData(id, name) {
    document.getElementById('selected-building-name').textContent = name;
    
    // Fetch Latest Readings
    const readingsRes = await fetch(`${API_URL}/buildings/${id}/latest`);
    const readings = await readingsRes.json();
    updateTable(readings);

    // Populate Metric Selector
    const metrics = [...new Set(readings.map(r => r.metric_name))];
    const select = document.getElementById('metric-select');
    select.innerHTML = '';
    select.disabled = false;
    
    metrics.forEach(m => {
        const opt = document.createElement('option');
        opt.value = m;
        opt.textContent = m;
        select.appendChild(opt);
    });

    // Default to energy_kwh if present, else first available
    let selectedMetric = metrics.includes('energy_kwh') ? 'energy_kwh' : metrics[0];
    select.value = selectedMetric;
    select.onchange = (e) => loadChartData(id, e.target.value);

    if (selectedMetric) loadChartData(id, selectedMetric);
}

async function loadChartData(buildingId, metric) {
    const tsRes = await fetch(`${API_URL}/buildings/${buildingId}/timeseries?metric=${metric}`);
    const tsData = await tsRes.json();
    updateChart(tsData, metric);
}

function updateTable(readings) {
    const tbody = document.querySelector('#readings-table tbody');
    tbody.innerHTML = '';
    readings.forEach(r => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${r.device_id}</td>
            <td>${r.metric_name}</td>
            <td>${r.value} ${r.unit}</td>
            <td>${r.delta.toFixed(2)}</td>
            <td class="${r.is_reset ? 'reset-flag' : ''}">${r.is_reset ? 'YES' : 'No'}</td>
            <td>${new Date(r.timestamp).toLocaleString()}</td>
        `;
        tbody.appendChild(row);
    });
}

function updateChart(data, metricName) {
    const ctx = document.getElementById('energyChart').getContext('2d');
    
    if (energyChart) {
        energyChart.destroy();
    }

    const labels = data.map(d => new Date(d.timestamp).toLocaleTimeString());
    const values = data.map(d => d.value);
    const deltas = data.map(d => d.delta);

    energyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: `Cumulative ${metricName}`,
                    data: values,
                    borderColor: 'rgb(75, 192, 192)',
                    yAxisID: 'y',
                },
                {
                    label: `Delta ${metricName}`,
                    data: deltas,
                    borderColor: 'rgb(255, 99, 132)',
                    yAxisID: 'y1',
                    type: 'bar'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { type: 'linear', display: true, position: 'left' },
                y1: { type: 'linear', display: true, position: 'right', grid: { drawOnChartArea: false } }
            }
        }
    });
}

// Initial Load
fetchBuildings();
