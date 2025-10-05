let sessionId = null;
let columnTypes = null;
let downloadUrl = null;

// File upload handler
document.getElementById('file-input').addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    document.getElementById('upload-progress').classList.remove('hidden');

    try {
        const response = await fetch('/upload/', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.status === 'success') {
            sessionId = data.session_id;
            columnTypes = data.column_types;
            
            // Display preview
            displayPreview(data.preview, data.columns);
            document.getElementById('row-count').textContent = data.shape.rows;
            document.getElementById('col-count').textContent = data.shape.columns;
            
            document.getElementById('preview-section').classList.remove('hidden');
            document.getElementById('cleaning-section').classList.remove('hidden');
        } else {
            alert('Error: ' + data.message);
        }
    } catch (error) {
        alert('Error uploading file: ' + error);
    } finally {
        document.getElementById('upload-progress').classList.add('hidden');
    }
});

// Display preview table
function displayPreview(data, columns) {
    const table = document.getElementById('preview-table');
    let html = '<thead class="bg-gray-100"><tr>';
    
    columns.forEach(col => {
        html += `<th class="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">${col}</th>`;
    });
    html += '</tr></thead><tbody class="bg-white divide-y divide-gray-200">';
    
    data.forEach((row, idx) => {
        html += '<tr class="hover:bg-gray-50">';
        columns.forEach(col => {
            html += `<td class="px-4 py-3 text-sm text-gray-700">${row[col] !== null ? row[col] : 'N/A'}</td>`;
        });
        html += '</tr>';
    });
    html += '</tbody>';
    
    table.innerHTML = html;
}

// Clean data handler
document.getElementById('clean-btn').addEventListener('click', async () => {
    const cleanConfig = {
        session_id: sessionId,
        remove_duplicates: document.getElementById('remove-duplicates').checked,
        duplicate_keep: document.getElementById('duplicate-keep').value,
        drop_threshold: parseInt(document.getElementById('drop-threshold').value),
        numeric_strategy: document.getElementById('numeric-strategy').value,
        categorical_strategy: document.getElementById('categorical-strategy').value,
        convert_datetime: true
    };

    try {
        const response = await fetch('/clean/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(cleanConfig)
        });

        const data = await response.json();

        if (data.status === 'success') {
            columnTypes = data.column_types;
            populateChartSelectors();
            displaySummary(data.summary);
            displayPreview(data.preview, Object.keys(data.preview[0]));
            
            document.getElementById('chart-section').classList.remove('hidden');
            document.getElementById('summary-section').classList.remove('hidden');
            
            alert('Data cleaned successfully!');
        } else {
            alert('Error: ' + data.message);
        }
    } catch (error) {
        alert('Error cleaning data: ' + error);
    }
});

// Populate chart selectors
function populateChartSelectors() {
    const catCols = columnTypes.categorical;
    const numCols = columnTypes.numeric;
    const dateCols = columnTypes.datetime;

    // Bar chart
    populateSelect('bar-cat-col', catCols);
    populateSelect('bar-num-col', numCols);

    // Line chart
    populateSelect('line-date-col', dateCols);
    populateSelect('line-num-col', numCols);

    // Histogram
    populateSelect('hist-num-col', numCols);

    // Pie chart
    populateSelect('pie-cat-col', catCols);
}

function populateSelect(id, options) {
    const select = document.getElementById(id);
    options.forEach(opt => {
        const option = document.createElement('option');
        option.value = opt;
        option.textContent = opt;
        select.appendChild(option);
    });
}

// Generate charts handler
document.getElementById('generate-btn').addEventListener('click', async () => {
    const chartConfig = {
        session_id: sessionId,
        bar_cat_col: document.getElementById('bar-cat-col').value,
        bar_num_col: document.getElementById('bar-num-col').value,
        bar_agg_type: document.getElementById('bar-agg-type').value,
        bar_top_n: parseInt(document.getElementById('bar-top-n').value),
        line_date_col: document.getElementById('line-date-col').value,
        line_num_col: document.getElementById('line-num-col').value,
        line_freq: document.getElementById('line-freq').value,
        hist_num_col: document.getElementById('hist-num-col').value,
        hist_bins: parseInt(document.getElementById('hist-bins').value),
        pie_cat_col: document.getElementById('pie-cat-col').value,
        pie_top_n: parseInt(document.getElementById('pie-top-n').value)
    };

    document.getElementById('charts-display').classList.remove('hidden');
    document.getElementById('charts-loading').classList.remove('hidden');
    document.getElementById('charts-grid').classList.add('hidden');

    try {
        const response = await fetch('/generate-charts/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(chartConfig)
        });

        const data = await response.json();

        if (data.status === 'ok') {
            downloadUrl = data.download_clean_csv_url;
            
            // Display all charts
            if (data.charts.bar) document.getElementById('bar-chart-img').src = data.charts.bar;
            if (data.charts.line) document.getElementById('line-chart-img').src = data.charts.line;
            if (data.charts.histogram) document.getElementById('histogram-img').src = data.charts.histogram;
            if (data.charts.pie) document.getElementById('pie-chart-img').src = data.charts.pie;
            
            document.getElementById('charts-loading').classList.add('hidden');
            document.getElementById('charts-grid').classList.remove('hidden');
        } else {
            alert('Error: ' + data.message);
        }
    } catch (error) {
        alert('Error generating charts: ' + error);
    }
});

// Download CSV handler
document.getElementById('download-csv-btn').addEventListener('click', () => {
    if (downloadUrl) {
        window.location.href = downloadUrl;
    }
});

// Display summary
function displaySummary(summary) {
    const container = document.getElementById('summary-content');
    let html = '';

    for (const [col, stats] of Object.entries(summary.columns)) {
        html += `
            <div class="bg-gradient-to-br from-gray-50 to-white rounded-lg p-4 border border-gray-200">
                <h4 class="font-bold text-gray-800 mb-2">${col}</h4>
                <p class="text-xs text-gray-500 mb-2">Type: ${stats.type}</p>
                <div class="space-y-1 text-sm">
                    <p><span class="font-semibold">Count:</span> ${stats.count}</p>
                    <p><span class="font-semibold">Missing:</span> ${stats.missing}</p>
                    <p><span class="font-semibold">Unique:</span> ${stats.unique}</p>
                    ${stats.mean !== undefined ? `<p><span class="font-semibold">Mean:</span> ${stats.mean.toFixed(2)}</p>` : ''}
                    ${stats.median !== undefined ? `<p><span class="font-semibold">Median:</span> ${stats.median.toFixed(2)}</p>` : ''}
                    ${stats.mode !== undefined ? `<p><span class="font-semibold">Mode:</span> ${stats.mode}</p>` : ''}
                </div>
            </div>
        `;
    }

    container.innerHTML = html;
}
