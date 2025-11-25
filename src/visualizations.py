from src.utils.utils import unused_space


def generate_matrix_visualization_html(part_dims, cell_dims, cols, rows, insert, box_details):
    """Generate complete HTML visualization with proper empty space display"""

    internal_dims = box_details['Internal Dimensions']
    insert_dims = insert['outer_dims']

    cols = int(cols)
    rows = int(rows)
    layers = int(box_details['Layers'])

    # Check if top layer is partial
    parts_per_full = box_details.get('Parts per Full Layer', insert['units_per_insert'])
    parts_in_top = box_details.get('Parts in Top Layer', parts_per_full)
    is_partial = box_details.get('Top Layer Partial', False)



    unused_dim, used_dim = unused_space(cols, rows, insert, box_details)
    used_length, used_width, used_height = used_dim
    unused_length, unused_width, unused_height = unused_dim

    max_display_width = 800
    scale = min(max_display_width / internal_dims[0], 1.5)

    scaled_used_length = used_length * scale
    scaled_used_width = used_width * scale
    scaled_unused_length = unused_length * scale
    scaled_unused_width = unused_width * scale

    cell_px_l = cell_dims[0] * scale
    cell_px_w = cell_dims[1] * scale

    return f"""
    <div class="visualization-container">
        <div class="viz-header">
            <h3>Insert Matrix Pattern Visualization</h3>
            <p class="text-muted">Complete View Analysis - {layers} Layers {f"(Top: {parts_in_top}/{parts_per_full} parts)" if is_partial else ""}</p>
        </div>

        <div class="info-card">
            <h4>Part & Cell Specifications</h4>
            <div class="specs-grid">
                <div class="spec-item">
                    <label>Part Dimensions (L×W×H)</label>
                    <value>{part_dims[0]} × {part_dims[1]} × {part_dims[2]} mm</value>
                </div>
                <div class="spec-item">
                    <label>Cell Dimensions (L×W×H)</label>
                    <value>{cell_dims[0]:.1f} × {cell_dims[1]:.1f} × {cell_dims[2] + 5} mm</value>
                </div>
                <div class="spec-item">
                    <label>Matrix Pattern (Cols×Rows)</label>
                    <value>{cols} × {rows}</value>
                </div>
                <div class="spec-item">
                    <label>Parts per Layer</label>
                    <value>{parts_per_full} (top: {parts_in_top})</value>
                </div>
                <div class="spec-item">
                    <label>Total Layers</label>
                    <value>{layers}</value>
                </div>
                <div class="spec-item">
                    <label>L:W Aspect Ratio</label>
                    <value>{(part_dims[0] / part_dims[1]):.2f}:1</value>
                </div>
            </div>
            <div class="unused-space-info">
                <strong>Space Usage:</strong><br>
                Used: {used_length:.0f}×{used_width:.0f}×{used_height:.0f}mm | 
                Unused: {unused_length:.0f}×{unused_width:.0f}×{unused_height:.0f}mm<br>
                Box Internal: {internal_dims[0]}×{internal_dims[1]}×{internal_dims[2]}mm
            </div>
        </div>

        <div class="legend">
            <div class="legend-item"><span class="color-box part-color"></span>Part Area</div>
            <div class="legend-item"><span class="color-box clearance-color"></span>2.5mm Clearance</div>
            <div class="legend-item"><span class="color-box insert-color"></span>Insert Material (Blue Border)</div>
            <div class="legend-item"><span class="color-box unused-color"></span>Unused Space (Gray)</div>
            <div class="legend-item"><span class="color-box box-boundary"></span>Box Boundary (Black)</div>
        </div>

        <!-- TOP VIEW -->
        <div class="view-section-full">
            <div class="view-title">Top View – Box Interior with Insert Matrix</div>
            <div class="matrix-viz-wrapper">
                <div style="display: inline-block; border: 4px solid #000; padding: 5px; background: #fff;">
                    <div style="border: 3px solid #1565C0; background: #1565C0; display: inline-block;">
                        <div id="top-view-grid-{id(insert)}"></div>
                    </div>
                </div>
            </div>
            <p class="view-label">
                Matrix: {cols} cols × {rows} rows = {parts_per_full} parts per full layer<br>
                Insert outer dims: {insert_dims[0]:.0f}×{insert_dims[1]:.0f}×{insert_dims[2]:.0f}mm <br>
                unused space: {unused_length:.0f}×{unused_width:.0f} mm (L x W)
                
            </p>
        </div>

        <!-- LENGTH-WISE FRONT VIEW -->
        <div class="view-section-full">
            <div class="view-title">Length-wise Front View (Looking along Width)</div>
            <div class="front-viz-wrapper">
                <div style="display: inline-block; border: 4px solid #000; padding: 5px; background: #fff;">
                    {f'<div style="width: {scaled_used_length + scaled_unused_length}px; height: 30px; background: #e0e0e0; border: 2px dashed #999; display: flex; align-items: center; justify-content: center; font-size: 10px; color: #666; margin-bottom: 2px;">Unused Height {unused_height:.0f}mm (Top)</div>' if unused_height > 0 else ''}
                    <div id="length-view-{id(insert)}"></div>
                </div>
            </div>
            <p class="view-label">
                Width: {used_length:.0f}mm ({cols} cells){f' + Unused: {unused_length:.0f}mm' if unused_length > 0 else ''} | Layers: {layers}<br>
                Each layer: {insert_dims[0]:.0f}×{insert_dims[1]:.0f}×{insert_dims[2]:.0f}mm <br>
                unused space: {unused_length:.0f}×{unused_height:.0f} mm (L x H)

            </p>
        </div>

        <!-- WIDTH-WISE FRONT VIEW -->
        <div class="view-section-full">
            <div class="view-title">Width-wise Front View (Looking along Length)</div>
            <div class="front-viz-wrapper">
                <div style="display: inline-block; border: 4px solid #000; padding: 5px; background: #fff;">
                    {f'<div style="width: {scaled_used_width + scaled_unused_width}px; height: 30px; background: #e0e0e0; border: 2px dashed #999; display: flex; align-items: center; justify-content: center; font-size: 10px; color: #666; margin-bottom: 2px;">Unused Height {unused_height:.0f}mm (Top)</div>' if unused_height > 0 else ''}
                    <div id="width-view-{id(insert)}"></div>
                </div>
            </div>
            <p class="view-label">
                Width: {used_width:.0f}mm ({rows} cells){f' + Unused: {unused_width:.0f}mm' if unused_width > 0 else ''} | Layers: {layers}<br>
                Each layer: {insert_dims[0]:.0f}×{insert_dims[1]:.0f}×{insert_dims[2]:.0f}mm <br>
                unused space: {unused_width:.0f}×{unused_height:.0f} mm (W x H)

            </p>
        </div>

        <div class="technical-details">
            <h4>Technical Details</h4>
            <ul>
                <li><strong>Insert Type:</strong> {insert['type']}</li>
                <li><strong>Material Spec:</strong> {insert.get('gsm_or_thickness', '5mm PP')}</li>
                <li><strong>Side Clearance:</strong> 2.5mm on all 4 sides</li>
                <li><strong>Top Gap:</strong> 5mm above parts</li>
                <li><strong>Insert Weight per Layer:</strong> {insert['weight_kg']} kg</li>
                <li><strong>Standing Category:</strong> {insert.get('standing_category', 'Normal')}</li>
                <li><strong>Insert Outer Dimensions:</strong> {insert_dims[0]:.0f} × {insert_dims[1]:.0f} × {insert_dims[2]:.0f} mm</li>
                <li><strong>Layer Config:</strong> {layers} layers ({parts_per_full} parts each{f", top layer: {parts_in_top} parts" if is_partial else ""})</li>
            </ul>
        </div>
    </div>

    <script>
    (function() {{
        const uid = '{id(insert)}';
        const cfg = {{
            cols: {cols}, rows: {rows}, layers: {layers},
            cellPxL: {cell_px_l}, cellPxW: {cell_px_w},
            partsInTop: {parts_in_top}, partsPerFull: {parts_per_full}
        }};

        function drawTopView() {{
            const grid = document.getElementById('top-view-grid-' + uid);
            if (!grid) return;

            const scaledUsedLength = {scaled_used_length};
            const scaledUsedWidth = {scaled_used_width};
            const scaledUnusedLength = {scaled_unused_length};
            const scaledUnusedWidth = {scaled_unused_width};
            const unusedLength = {unused_length};
            const unusedWidth = {unused_width};

            let html = '';

            // Draw rows with cells + unused space on right
            for (let r = 0; r < cfg.rows; r++) {{
                html += '<div style="display: flex;">';
                // Active cells
                for (let c = 0; c < cfg.cols; c++) {{
                    const num = r * cfg.cols + c + 1;
                    html += `<div style="width: ${{cfg.cellPxL}}px; height: ${{cfg.cellPxW}}px; background: #E3F2FD; border: 1px solid #1565C0; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: bold; color: #1565C0;">${{num}}</div>`;
                }}
                // Unused space on right (with grid lines)
                if (unusedLength > 0) {{
                    html += `<div style="width: ${{scaledUnusedLength}}px; height: ${{cfg.cellPxW}}px; background: #e0e0e0; border: 1px solid #999; border-left: 2px dashed #999; display: flex; align-items: center; justify-content: center; font-size: 9px; color: #666;">${{r === 0 ? 'Unused<br>' + unusedLength.toFixed(0) + 'mm' : ''}}</div>`;
                }}
                html += '</div>';
            }}

            // Unused space at bottom (with grid lines)
            if (unusedWidth > 0) {{
                html += '<div style="display: flex; border-top: 2px dashed #999;">';
                for (let c = 0; c < cfg.cols; c++) {{
                    html += `<div style="width: ${{cfg.cellPxL}}px; height: ${{scaledUnusedWidth}}px; background: #e0e0e0; border: 1px solid #999; display: flex; align-items: center; justify-content: center; font-size: 9px; color: #666;"></div>`;
                }}
                if (unusedLength > 0) {{
                    html += `<div style="width: ${{scaledUnusedLength}}px; height: ${{scaledUnusedWidth}}px; background: #e0e0e0; border: 1px solid #999; border-left: 2px dashed #999; border-top: 2px dashed #999; display: flex; align-items: center; justify-content: center; font-size: 9px; color: #666;">Unused<br>${{unusedWidth.toFixed(0)}}mm</div>`;
                }}
                html += '</div>';
            }}

            grid.innerHTML = html;
        }}

        function drawLengthView() {{
            const view = document.getElementById('length-view-' + uid);
            if (!view) return;

            const scaledUnusedLength = {scaled_unused_length};
            const unusedLength = {unused_length};

            let html = '<div style="border: 3px solid #1565C0; background: #f0f0f0; display: inline-flex; flex-direction: column;">';

            for (let l = cfg.layers; l >= 1; l--) {{
                const isTopLayer = (l === cfg.layers);
                const partsThisLayer = isTopLayer ? cfg.partsInTop : cfg.partsPerFull;

                // Main layer row with cells + unused space
                html += `<div style="display: flex; position: relative;">`;
                html += `<span style="position: absolute; left: -30px; top: 50%; transform: translateY(-50%); font-size: 10px; font-weight: bold;">L${{l}}<br>(${{partsThisLayer}})</span>`;

                // Cells section
                html += `<div style="display: flex; align-items: flex-end; background: #E3F2FD; border-top: 1px solid #000; border-bottom: 1px solid #000; border-left: 1px solid #000; height: 50px;">`;
                for (let c = 0; c < cfg.cols; c++) {{
                    html += `<div style="width: ${{cfg.cellPxL}}px; height: 40px; background: #4CAF50; border: 1px solid #2E7D32; display: flex; align-items: center; justify-content: center; color: white; font-size: 9px; font-weight: bold; margin: 2px;">${{c+1}}</div>`;
                }}
                html += '</div>';

                // Unused space on right
                if (unusedLength > 0) {{
                    html += `<div style="width: ${{scaledUnusedLength}}px; height: 50px; background: #e0e0e0; border-top: 1px solid #000; border-bottom: 1px solid #000; border-right: 1px solid #000; border-left: 2px dashed #999; display: flex; align-items: center; justify-content: center; font-size: 9px; color: #666;">${{l === cfg.layers ? 'Unused<br>' + unusedLength.toFixed(0) + 'mm' : ''}}</div>`;
                }}

                html += '</div>';

                // Separator between layers - extends full width
                if (l > 1) {{
                    html += `<div style="height: 3px; background: #000;"></div>`;
                }}
            }}
            html += '</div>';
            view.innerHTML = html;
        }}

        function drawWidthView() {{
            const view = document.getElementById('width-view-' + uid);
            if (!view) return;

            const scaledUnusedWidth = {scaled_unused_width};
            const unusedWidth = {unused_width};

            let html = '<div style="border: 3px solid #1565C0; background: #f0f0f0; display: inline-flex; flex-direction: column;">';

            for (let l = cfg.layers; l >= 1; l--) {{
                const isTopLayer = (l === cfg.layers);
                const partsThisLayer = isTopLayer ? cfg.partsInTop : cfg.partsPerFull;

                // Main layer row with cells + unused space
                html += `<div style="display: flex; position: relative;">`;
                html += `<span style="position: absolute; left: -30px; top: 50%; transform: translateY(-50%); font-size: 10px; font-weight: bold;">L${{l}}<br>(${{partsThisLayer}})</span>`;

                // Cells section
                html += `<div style="display: flex; align-items: flex-end; background: #E3F2FD; border-top: 1px solid #000; border-bottom: 1px solid #000; border-left: 1px solid #000; height: 50px;">`;
                for (let r = 0; r < cfg.rows; r++) {{
                    html += `<div style="width: ${{cfg.cellPxW}}px; height: 40px; background: #4CAF50; border: 1px solid #2E7D32; display: flex; align-items: center; justify-content: center; color: white; font-size: 9px; font-weight: bold; margin: 2px;">${{r+1}}</div>`;
                }}
                html += '</div>';

                // Unused space on right
                if (unusedWidth > 0) {{
                    html += `<div style="width: ${{scaledUnusedWidth}}px; height: 50px; background: #e0e0e0; border-top: 1px solid #000; border-bottom: 1px solid #000; border-right: 1px solid #000; border-left: 2px dashed #999; display: flex; align-items: center; justify-content: center; font-size: 9px; color: #666;">${{l === cfg.layers ? 'Unused<br>' + unusedWidth.toFixed(0) + 'mm' : ''}}</div>`;
                }}

                html += '</div>';

                // Separator between layers - extends full width
                if (l > 1) {{
                    html += `<div style="height: 3px; background: #000;"></div>`;
                }}
            }}
            html += '</div>';
            view.innerHTML = html;
        }}

        setTimeout(function() {{
            drawTopView();
            drawLengthView();
            drawWidthView();
        }}, 100);
    }})();
    </script>
    """


def generate_3d_visualization_html(part_dims, cell_dims, cols, rows, insert, box_details):
    """Generate interactive 3D visualization using Three.js"""

    # < script src = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js" > < / script >

    internal_dims = box_details['Internal Dimensions']
    insert_dims = insert['outer_dims']
    layers = int(box_details['Layers'])
    parts_per_full = box_details.get('Parts per Full Layer', insert['units_per_insert'])
    parts_in_top = box_details.get('Parts in Top Layer', parts_per_full)

    # Calculate dimensions in a scale that works well for Three.js
    scale_factor = 0.01  # Convert mm to Three.js units

    box_l = internal_dims[0] * scale_factor
    box_w = internal_dims[1] * scale_factor
    box_h = internal_dims[2] * scale_factor

    part_l = part_dims[0] * scale_factor
    part_w = part_dims[1] * scale_factor
    part_h = part_dims[2] * scale_factor

    insert_h = insert_dims[2] * scale_factor
    separator_thickness = 0.005  # 5mm in Three.js units

    return f"""
    <div class="viz-3d-container" style="margin: 20px 0;">
        <div class="viz-header">
            <h4>Interactive 3D View</h4>
            <p class="text-muted">Rotate: Left Click + Drag | Zoom: Scroll | Pan: Right Click + Drag</p>
        </div>
        <div id="canvas-3d-{id(insert)}" style="width: 100%; height: 600px; border: 2px solid #ddd; border-radius: 8px; background: linear-gradient(to bottom, #e3f2fd 0%, #ffffff 100%);"></div>
        <div style="margin-top: 10px; text-align: center;">
            <button onclick="reset3DView_{id(insert)}()" style="padding: 8px 16px; background: #1565C0; color: white; border: none; border-radius: 4px; cursor: pointer; margin: 0 5px;">Reset View</button>
            <button onclick="toggle3DExplode_{id(insert)}()" style="padding: 8px 16px; background: #43A047; color: white; border: none; border-radius: 4px; cursor: pointer; margin: 0 5px;">Explode View</button>
            <button onclick="toggleWireframe_{id(insert)}()" style="padding: 8px 16px; background: #E91E63; color: white; border: none; border-radius: 4px; cursor: pointer; margin: 0 5px;">Toggle Wireframe</button>
        </div>
        <div class="legend" style="margin-top: 15px; display: flex; justify-content: center; gap: 20px; flex-wrap: wrap;">
            <div class="legend-item"><span class="color-box" style="background: #4CAF50; border: 1px solid #2E7D32;"></span>Parts</div>
            <div class="legend-item"><span class="color-box" style="background: #2196F3; border: 1px solid #1565C0;"></span>Inserts</div>
            <div class="legend-item"><span class="color-box" style="background: #FFC107; border: 1px solid #F57C00;"></span>Separators</div>
            <div class="legend-item"><span class="color-box" style="background: rgba(158, 158, 158, 0.2); border: 1px solid #666;"></span>Box (Transparent)</div>
        </div>
    </div>

   
    <script>
    (function() {{
        const uid = '{id(insert)}';
        const container = document.getElementById('canvas-3d-' + uid);
        if (!container) return;

        // Scene setup
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0xf5f5f5);

        const camera = new THREE.PerspectiveCamera(50, container.clientWidth / container.clientHeight, 0.1, 1000);
        const renderer = new THREE.WebGLRenderer({{ antialias: true }});
        renderer.setSize(container.clientWidth, container.clientHeight);
        renderer.shadowMap.enabled = true;
        container.appendChild(renderer.domElement);

        // Lighting
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        scene.add(ambientLight);

        const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
        directionalLight.position.set(10, 10, 10);
        directionalLight.castShadow = true;
        scene.add(directionalLight);

        const directionalLight2 = new THREE.DirectionalLight(0xffffff, 0.4);
        directionalLight2.position.set(-10, -10, -5);
        scene.add(directionalLight2);

        // Group for all objects
        const boxGroup = new THREE.Group();
        scene.add(boxGroup);

        // Box dimensions
        const boxL = {box_l}, boxW = {box_w}, boxH = {box_h};
        const partL = {part_l}, partW = {part_w}, partH = {part_h};
        const insertH = {insert_h};
        const separatorThickness = {separator_thickness};
        const cols = {cols}, rows = {rows}, layers = {layers};
        const partsPerFull = {parts_per_full};
        const partsInTop = {parts_in_top};

        let exploded = false;
        let wireframeMode = false;
        const allObjects = [];

        // Create transparent box outline
        const boxGeometry = new THREE.BoxGeometry(boxL, boxH, boxW);
        const boxMaterial = new THREE.MeshPhongMaterial({{
            color: 0x9e9e9e,
            transparent: true,
            opacity: 0.15,
            side: THREE.DoubleSide
        }});
        const boxMesh = new THREE.Mesh(boxGeometry, boxMaterial);
        boxMesh.position.set(0, 0, 0);

        const boxEdges = new THREE.EdgesGeometry(boxGeometry);
        const boxLines = new THREE.LineSegments(boxEdges, new THREE.LineBasicMaterial({{ color: 0x333333, linewidth: 2 }}));
        boxMesh.add(boxLines);
        boxGroup.add(boxMesh);

        // Create layers
        for (let layer = 0; layer < layers; layer++) {{
            const isTopLayer = (layer === layers - 1);
            const partsThisLayer = isTopLayer ? partsInTop : partsPerFull;
            const layerY = -boxH/2 + (layer * (insertH + separatorThickness)) + insertH/2;

            // Create separator below this layer
            const sepGeometry = new THREE.BoxGeometry(boxL * 0.95, separatorThickness, boxW * 0.95);
            const sepMaterial = new THREE.MeshPhongMaterial({{ color: 0xFFC107, transparent: true, opacity: 0.8 }});
            const separator = new THREE.Mesh(sepGeometry, sepMaterial);
            separator.position.set(0, layerY - insertH/2 - separatorThickness/2, 0);
            separator.userData = {{ type: 'separator', layer: layer }};
            boxGroup.add(separator);
            allObjects.push(separator);

            // Create insert frame
            const insertGeometry = new THREE.BoxGeometry(boxL * 0.95, insertH, boxW * 0.95);
            const insertMaterial = new THREE.MeshPhongMaterial({{ 
                color: 0x2196F3, 
                transparent: true, 
                opacity: 0.3,
                side: THREE.DoubleSide 
            }});
            const insertMesh = new THREE.Mesh(insertGeometry, insertMaterial);
            insertMesh.position.set(0, layerY, 0);

            const insertEdges = new THREE.EdgesGeometry(insertGeometry);
            const insertLines = new THREE.LineSegments(insertEdges, new THREE.LineBasicMaterial({{ color: 0x1565C0, linewidth: 2 }}));
            insertMesh.add(insertLines);
            insertMesh.userData = {{ type: 'insert', layer: layer }};
            boxGroup.add(insertMesh);
            allObjects.push(insertMesh);

            // Create parts in grid
            let partCount = 0;
            const startX = -boxL/2 + partL/2 + 0.025;
            const startZ = -boxW/2 + partW/2 + 0.025;
            const spacingL = (boxL * 0.9) / cols;
            const spacingW = (boxW * 0.9) / rows;

            for (let row = 0; row < rows && partCount < partsThisLayer; row++) {{
                for (let col = 0; col < cols && partCount < partsThisLayer; col++) {{
                    const partGeometry = new THREE.BoxGeometry(partL * 0.9, partH * 0.9, partW * 0.9);
                    const partMaterial = new THREE.MeshPhongMaterial({{ 
                        color: 0x4CAF50,
                        transparent: true,
                        opacity: 0.85
                    }});
                    const part = new THREE.Mesh(partGeometry, partMaterial);

                    part.position.set(
                        startX + col * spacingL,
                        layerY,
                        startZ + row * spacingW
                    );

                    part.userData = {{ type: 'part', layer: layer, row: row, col: col }};
                    boxGroup.add(part);
                    allObjects.push(part);
                    partCount++;
                }}
            }}
        }}

        // Add top separator
        const topSepGeometry = new THREE.BoxGeometry(boxL * 0.95, separatorThickness, boxW * 0.95);
        const topSepMaterial = new THREE.MeshPhongMaterial({{ color: 0xFFC107, transparent: true, opacity: 0.8 }});
        const topSeparator = new THREE.Mesh(topSepGeometry, topSepMaterial);
        topSeparator.position.set(0, -boxH/2 + layers * (insertH + separatorThickness) + separatorThickness/2, 0);
        topSeparator.userData = {{ type: 'separator', layer: layers }};
        boxGroup.add(topSeparator);
        allObjects.push(topSeparator);

        // Camera position
        const maxDim = Math.max(boxL, boxW, boxH);
        camera.position.set(maxDim * 1.5, maxDim * 1.2, maxDim * 1.5);
        camera.lookAt(0, 0, 0);

        // Mouse controls
        let isDragging = false;
        let previousMousePosition = {{ x: 0, y: 0 }};
        let rotationSpeed = 0.005;

        container.addEventListener('mousedown', (e) => {{
            isDragging = true;
            previousMousePosition = {{ x: e.clientX, y: e.clientY }};
        }});

        container.addEventListener('mousemove', (e) => {{
            if (!isDragging) return;

            const deltaX = e.clientX - previousMousePosition.x;
            const deltaY = e.clientY - previousMousePosition.y;

            boxGroup.rotation.y += deltaX * rotationSpeed;
            boxGroup.rotation.x += deltaY * rotationSpeed;

            previousMousePosition = {{ x: e.clientX, y: e.clientY }};
        }});

        container.addEventListener('mouseup', () => {{ isDragging = false; }});
        container.addEventListener('mouseleave', () => {{ isDragging = false; }});

        // Zoom
        container.addEventListener('wheel', (e) => {{
            e.preventDefault();
            const zoomSpeed = 0.1;
            const delta = e.deltaY > 0 ? 1 + zoomSpeed : 1 - zoomSpeed;
            camera.position.multiplyScalar(delta);
        }});

        // Animation loop
        function animate() {{
            requestAnimationFrame(animate);
            renderer.render(scene, camera);
        }}
        animate();

        // Reset view function
        window['reset3DView_' + uid] = function() {{
            camera.position.set(maxDim * 1.5, maxDim * 1.2, maxDim * 1.5);
            camera.lookAt(0, 0, 0);
            boxGroup.rotation.set(0, 0, 0);
            if (exploded) {{
                window['toggle3DExplode_' + uid]();
            }}
        }};

        // Explode view function
        window['toggle3DExplode_' + uid] = function() {{
            exploded = !exploded;
            const explodeFactor = exploded ? 1.5 : 1/1.5;

            allObjects.forEach(obj => {{
                if (obj.userData.type === 'separator' || obj.userData.type === 'insert') {{
                    obj.position.y *= explodeFactor;
                }} else if (obj.userData.type === 'part') {{
                    obj.position.y *= explodeFactor;
                }}
            }});
        }};

        // Wireframe toggle
        window['toggleWireframe_' + uid] = function() {{
            wireframeMode = !wireframeMode;
            allObjects.forEach(obj => {{
                if (obj.material) {{
                    obj.material.wireframe = wireframeMode;
                }}
            }});
        }};

        // Handle window resize
        window.addEventListener('resize', () => {{
            camera.aspect = container.clientWidth / container.clientHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(container.clientWidth, container.clientHeight);
        }});
    }})();
    </script>
    """

def generate_truck_visualization_html(truck_rec, box_details):
    """Generate truck loading visualization"""

    truck_dims = truck_rec['truck_dims']
    box_dims = box_details['Box Dimensions']
    boxes_per_truck = truck_rec['boxes_per_truck']

    boxes_length = truck_dims[0] // box_dims[0]
    boxes_width = truck_dims[1] // box_dims[1]
    boxes_height = truck_dims[2] // box_dims[2]

    max_display_length = min(boxes_length, 12)
    max_display_width = min(boxes_width, 8)

    html = f"""
    <div class="truck-viz-container">
        <h4>Truck Loading Pattern - {truck_rec['truck_name']}</h4>
        <div class="truck-info">
            <strong>Truck Dimensions:</strong> {truck_dims[0]} × {truck_dims[1]} × {truck_dims[2]} mm<br>
            <strong>Box Dimensions:</strong> {box_dims[0]} × {box_dims[1]} × {box_dims[2]} mm<br>
            <strong>Total Boxes:</strong> {boxes_per_truck} ({boxes_length}L × {boxes_width}W × {boxes_height}H)
        </div>
        <div class="truck-grid-wrapper">
            <div class="truck-grid">
    """

    for w in range(max_display_width):
        html += '<div class="truck-row">'
        for l in range(max_display_length):
            box_number = (w * boxes_length) + l + 1
            if box_number <= boxes_per_truck:
                html += f'<div class="truck-box filled" title="Box {box_number}">{box_number}</div>'
            else:
                html += '<div class="truck-box empty">-</div>'
        html += '</div>'

    html += """
            </div>
        </div>
    """

    if boxes_length > max_display_length or boxes_width > max_display_width:
        html += f'<p class="truncate-note">Displaying {max_display_width}×{max_display_length} of {boxes_width}×{boxes_length} total arrangement</p>'

    if boxes_height > 1:
        html += f'<p class="stacking-note"><strong>Stacking:</strong> {boxes_height} layers high</p>'

    html += f"""
        <div class="utilization-info">
            <strong>Utilization:</strong> 
            Volume {truck_rec['volume_utilization']:.1f}% | 
            Weight {truck_rec['weight_utilization']:.1f}%
        </div>
    </div>
    """

    return html
