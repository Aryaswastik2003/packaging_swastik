document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('optimizationForm');
    const forkliftCheckbox = document.getElementById('forkliftCheckbox');
    const forkliftDetails = document.getElementById('forkliftDetails');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');

    // Toggle forklift details
    forkliftCheckbox.addEventListener('change', function() {
        forkliftDetails.style.display = this.checked ? 'block' : 'none';
    });

    // Handle route type checkboxes
    const routeCheckboxes = ['highway', 'semiUrban', 'village'];
    routeCheckboxes.forEach(route => {
        const checkbox = document.getElementById(route + 'Check');
        const input = document.getElementById(route + 'Pct');

        if (checkbox && input) {
            checkbox.addEventListener('change', function() {
                input.disabled = !this.checked;
                if (this.checked) {
                    updateRoutePercentages();
                } else {
                    input.value = 0;
                }
            });

            input.addEventListener('change', updateRoutePercentages);
        }
    });

    function updateRoutePercentages() {
        const checked = routeCheckboxes.filter(route => {
            const checkbox = document.getElementById(route + 'Check');
            return checkbox && checkbox.checked;
        });
        if (checked.length > 0) {
            const equalShare = Math.floor(100 / checked.length);
            const remainder = 100 - (equalShare * checked.length);

            checked.forEach((route, index) => {
                const input = document.getElementById(route + 'Pct');
                if (input) {
                    input.value = equalShare + (index === 0 ? remainder : 0);
                }
            });
        }
    }

    // Form submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const formData = new FormData(form);
        const data = {};

        // Collect form data
        for (let [key, value] of formData.entries()) {
            if (key.includes('pct')) {
                data[key] = parseFloat(value) || 0;
            } else if (key === 'stacking_allowed' || key === 'forklift_available' ||
                       key === 'highway' || key === 'semi_urban' || key === 'village') {
                data[key] = true;
            } else {
                data[key] = value;
            }
        }

        // Set unchecked checkboxes to false
        if (!formData.has('stacking_allowed')) data.stacking_allowed = false;
        if (!formData.has('forklift_available')) data.forklift_available = false;
        if (!formData.has('highway')) data.highway = false;
        if (!formData.has('semi_urban')) data.semi_urban = false;
        if (!formData.has('village')) data.village = false;

        // Show loading
        loading.style.display = 'block';
        results.style.display = 'none';

        try {
            const response = await fetch('/optimize', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            loading.style.display = 'none';

            if (result.success) {
                displayResults(result);
                results.style.display = 'block';
                results.scrollIntoView({ behavior: 'smooth' });
            } else {
                displayError(result);
            }
        } catch (error) {
            loading.style.display = 'none';
            alert('Error: ' + error.message);
        }
    });

    function displayResults(result) {
    const box = result.box_details;
    const insert = result.insert_details;
    const separator = result.separator_details;
    const cost = result.cost_breakdown;

    let html = `
    <div class="result-card">
        <h3>🏆 Recommended Packaging Solution</h3>

        <div class="info-card">
            <h4>Box Recommendation: ${box['Box Type']}</h4>
            ${box.image ? `
            <div style="text-align: center; margin: 15px 0;">
                <img src="${box.image}"
                     alt="${box['Box Type']}"
                     style="max-width: 500px; max-height: 400px; border: 1px solid #ddd; border-radius: 4px;">
            </div>
            ` : ''}
            <div class="specs-grid">
                    <div class="spec-item">
                        <label>Box Dimensions (L×W×H)</label>
                        <value>${box['Box Dimensions'][0]} × ${box['Box Dimensions'][1]} × ${box['Box Dimensions'][2]} mm</value>
                    </div>
                    <div class="spec-item">
                        <label>Internal Dimensions</label>
                        <value>${box['Internal Dimensions'][0]} × ${box['Internal Dimensions'][1]} × ${box['Internal Dimensions'][2]} mm</value>
                    </div>
                    <div class="spec-item">
                        <label>Max Parts per Box</label>
                        <value>${box['Max Parts']}</value>
                    </div>
                    <div class="spec-item">
                        <label>Layers</label>
                        <value>${box['Layers']}</value>
                    </div>
                    <div class="spec-item">
                        <label>Boxes Required/Year</label>
                        <value>${box['Boxes/Year']}</value>
                    </div>
                    <div class="spec-item">
                        <label>Cost per Part</label>
                        <value style="color:#E91E63;">₹${cost.cost_per_part.toFixed(2)}</value>
                    </div>
                    <div class="spec-item">
                        <label>Annual Total Cost</label>
                        <value style="color:#E91E63; font-size: 1.3em; font-weight: bold;">₹${box['Annual Cost'].toLocaleString()}</value>
                    </div>
                </div>

            </div>

            <div class="specs-grid">
                <div class="spec-item">
                    <label>Box Capacity</label>
                    <value>${box['Capacity']} kg</value>
                </div>
                <div class="spec-item">
                    <label>Total Weight</label>
                    <value>${box['Total Weight'].toFixed(2)} kg</value>
                </div>
                <div class="spec-item">
                    <label>Parts Efficiency</label>
                    <value>${box['Parts Efficiency %'].toFixed(1)}%</value>
                </div>
                <div class="spec-item">
                    <label>Box Utilization</label>
                    <value>${box['Box Used %'].toFixed(1)}%</value>
                </div>
            </div>


            <div class="info-card">
                <h4>Cost Breakdown</h4>
                <ul>
                    <li><strong>Box Handling Cost:</strong> ₹${cost.handling_cost_per_box.toFixed(2)} per box</li>
                    <li><strong>Packaging Asset Cost:</strong> ₹${cost.asset_cost_per_box.toFixed(2)} per box</li>
                    <li><strong>Total Cost per Box:</strong> ₹${cost.total_cost_per_box.toFixed(2)}</li>
                </ul>
            </div>

            <div class="info-card">
                <h4>Weight Breakdown</h4>
                <div style="background: #f0f8ff; padding: 10px; border-radius: 5px; margin-bottom: 10px; font-family: monospace; font-size: 13px;">
                    <strong>Weight Calculation:</strong><br>
                    ${box['Capacity']} kg ≥ (${box['Max Parts']} × ${result.inputs?.part_weight || 'N/A'} kg) + ${box['Weight Breakdown'].Inserts} kg + (${box['Layers'] + 1} × ${(box['Weight Breakdown'].Separators / (box['Layers'] + 1)).toFixed(2)} kg) + ${box['Weight Breakdown'].Box} kg = ${box['Total Weight'].toFixed(2)} kg
                </div>
                <ul>
                    <li><strong>Parts:</strong> ${box['Weight Breakdown'].Parts} kg (${box['Max Parts']} parts)</li>
                    <li><strong>Inserts:</strong> ${box['Weight Breakdown'].Inserts} kg (${box['Layers']} layers)</li>
                    <li><strong>Separators:</strong> ${box['Weight Breakdown'].Separators} kg (${box['Layers'] + 1} units)</li>
                    <li><strong>Box:</strong> ${box['Weight Breakdown'].Box} kg</li>${box['Weight Breakdown'].Joints ? `
                    <li><strong>Parts + Inserts + Separator:</strong> ${box['Weight Breakdown'].Joints} kg</li>` : ''}
                    <li><strong>Parts + Inserts + Separators + Box :</strong> ${box['Weight Breakdown'].With_Box} kg</li>
                </ul>
            </div>
        </div>

        <div class="result-card">
            <h3>🧩 Insert & Separator Design</h3>

            <div class="specs-grid">
                <div class="spec-item">
                    <label>Insert Type</label>
                    <value>${insert.type}</value>
                </div>
                <div class="spec-item">
                    <label>Matrix Pattern</label>
                    <value>${insert.matrix[0]} × ${insert.matrix[1]}</value>
                </div>
                <div class="spec-item">
                    <label>Parts per Insert</label>
                    <value>${insert.units_per_insert}</value>
                </div>
                <div class="spec-item">
                    <label>Material Spec</label>
                    <value>${insert.gsm_or_thickness}</value>
                </div>
                <div class="spec-item">
                    <label>Insert Weight per Layer</label>
                    <value>${insert.weight_kg} kg</value>
                </div>
                <div class="spec-item">
                    <label>Standing Category</label>
                    <value>${insert.standing_category}</value>
                </div>
            </div>

            <div class="info-card">
                <strong>Cell Dimensions:</strong> ${insert.cell_dims[0]} × ${insert.cell_dims[1]} × ${insert.cell_dims[2]} mm<br>
                <strong>Part Orientation:</strong> ${insert.part_orientation[0]} × ${insert.part_orientation[1]} × ${insert.part_orientation[2]} mm<br>
                <strong>Note:</strong> ${insert.note}
            </div>

            <div class="info-card">
                <h4>Separator Details</h4>
                <strong>Thickness:</strong> ${separator.thickness} mm<br>
                <strong>GSM:</strong> ${separator.gsm} gsm<br>
                <strong>Each Separator weight:</strong> ${separator.weight_kg} kg<br>
                <strong>Cost per Kg:</strong> ${separator.cost_per_kg} / Rs. <br>
                <strong>Min Weight Capacity:</strong> ${separator.min_kg} kg<br>
                <strong>Max Weight Capacity:</strong> ${separator.max_kg} kg<br>
            </div>
        </div>
    `;

//    if (result.viz_3d_html) {
//        html += `<div class="result-card">${result.viz_3d_html}</div>`;
//    }

//    // Add matrix visualization WITHOUT the script tags
//    if (result.matrix_viz_html) {
//        // Remove script tags from the HTML
//        const vizHtmlWithoutScript = result.matrix_viz_html.replace(/<script[\s\S]*?<\/script>/gi, '');
//        html += `
//            <div class="result-card">
//                <div style="text-align: center; margin-bottom: 10px;">
//                    <small style="color: #666;">Detailed 2D Technical Drawings</small>
//                </div>
//                ${vizHtmlWithoutScript}
//            </div>`;
//    }


    // Add matrix visualization WITHOUT the script tags
    if (result.matrix_viz_html) {
        // Remove script tags from the HTML
        const vizHtmlWithoutScript = result.matrix_viz_html.replace(/<script[\s\S]*?<\/script>/gi, '');
        html += `<div class="result-card">${vizHtmlWithoutScript}</div>`;
    }

    // Add alternatives...
    if (result.alternative_options && result.alternative_options.length > 0) {
        html += `
            <div class="result-card">
                <h3>🎛️ Alternative Options (sorted by cost)</h3>
                <table class="alternatives-table">
                    <thead>
                        <tr>
                            <th>Box Type</th>
                            <th>Parts/Box</th>
                            <th>Annual Cost</th>
                            <th>Cost/Part</th>
                            <th>Parts Efficiency</th>
                            <th>Box Used</th>
                        </tr>
                    </thead>
                    <tbody>
        `;

        result.alternative_options.forEach((alt, i) => {
            const altBox = alt;
            const altCost = alt.cost_breakdown;
            html += `
                <tr>
                    <td>${altBox['Box Type']} (${altBox['Box Dimensions'][0]}×${altBox['Box Dimensions'][1]}×${altBox['Box Dimensions'][2]})</td>
                    <td>${altBox['Max Parts']}</td>
                    <td>₹${altBox['Annual Cost'].toLocaleString()}</td>
                    <td>₹${altCost.cost_per_part.toFixed(2)}</td>
                    <td>${altBox['Parts Efficiency %'].toFixed(1)}%</td>
                    <td>${altBox['Box Used %'].toFixed(1)}%</td>
                </tr>
            `;
        });

        html += `
                    </tbody>
                </table>
            </div>
        `;
    }

    // Add truck optimization
    if (result.truck_viz_html) {
        html += `
            <div class="result-card">
                <h3>🚛 Truck Optimization</h3>
                ${result.truck_viz_html}
            </div>
        `;

        if (result.truck_recommendations && result.truck_recommendations.length > 1) {
            html += `
                <div class="result-card">
                    <h3>📊 Alternative Trucks Comparison</h3>
                    <table class="alternatives-table">
                        <thead>
                            <tr>
                                <th>Truck</th>
                                <th>Parts/Truck</th>
                                <th>Cost/Part</th>
                                <th>CO₂/Part (kg)</th>
                                <th>Volume Util</th>
                                <th>Weight Util</th>
                            </tr>
                        </thead>
                        <tbody>
            `;

            result.truck_recommendations.forEach(truck => {
                html += `
                    <tr>
                        <td>${truck.truck_name}</td>
                        <td>${truck.total_parts_per_truck.toLocaleString()}</td>
                        <td>₹${truck.cost_per_part.toFixed(2)}</td>
                        <td>${truck.co2_per_part.toFixed(3)}</td>
                        <td>${truck.volume_utilization.toFixed(1)}%</td>
                        <td>${truck.weight_utilization.toFixed(1)}%</td>
                    </tr>
                `;
            });

            html += `
                        </tbody>
                    </table>
                </div>
            `;
        }
    }

    // Insert HTML first
    document.getElementById('resultsContent').innerHTML = html;

    // NOW execute the visualization script after DOM is ready
    if (result.matrix_viz_html) {
        // Extract and execute the script
        const scriptMatch = result.matrix_viz_html.match(/<script[\s\S]*?>([\s\S]*?)<\/script>/i);
        if (scriptMatch && scriptMatch[1]) {
            try {
                // Wait a bit for DOM to fully render
                setTimeout(() => {
                    eval(scriptMatch[1]);
                    console.log('Visualization script executed');
                }, 100);
            } catch(e) {
                console.error('Error executing visualization script:', e);
            }
        }
    }
}

    function displayError(result) {
        let html = `
            <div class="result-card" style="border-left: 4px solid #f44336;">
                <h3 style="color: #f44336;">❌ No Suitable Packaging Found</h3>
                <p>${result.error || 'Unable to find suitable packaging configuration.'}</p>
        `;

        if (result.rejection_log && Object.keys(result.rejection_log).length > 0) {
            html += `
                <div class="info-card" style="background: #ffebee; border-color: #f44336;">
                    <h4>Rejection Details:</h4>
                    <ul>
            `;

            for (const [box, reason] of Object.entries(result.rejection_log)) {
                html += `<li><strong>${box}:</strong> ${reason}</li>`;
            }

            html += `
                    </ul>
                </div>
            `;
        }

        html += '</div>';

        document.getElementById('resultsContent').innerHTML = html;
        results.style.display = 'block';
        results.scrollIntoView({ behavior: 'smooth' });
    }
});