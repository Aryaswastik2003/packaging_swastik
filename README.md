#  Packaging and Logistics Assistant

A comprehensive web application that optimizes packaging design and logistics truck routing. The system intelligently recommends the best boxes, inserts, and separators for your products while calculating optimal truck utilization and transportation costs.


## Project Overview

The **Packaging and Logistics Assistant** is an intelligent optimization platform that helps businesses:

- **Design optimal packaging** for products with custom inserts and separators
- **Minimize packaging costs** while maintaining product safety
- **Maximize truck utilization** by calculating optimal box arrangements
- **Calculate transportation expenses** including fuel, handling, and asset costs
- **Track environmental impact** through CO2 emissions calculations
- **Manage pricing and logistics data** with an admin dashboard

This system uses advanced algorithms to balance multiple factors: weight constraints, dimensional efficiency, product fragility levels, and annual volume requirements.


##  Key Features

### Smart Box Recommendation
- Analyzes 100+ box types against product dimensions and weight
- Recommends best box with cost-per-part calculations
- Provides 4+ alternative options for comparison
- Displays rejection reasons for unsuitable boxes

### Custom Insert Design
- Automatically designs protective inserts based on product fragility
- Calculates volume efficiency and material specifications
- Supports multiple part orientations and stacking configurations
- Generates detailed weight breakdowns

###  Packaging Cost Analysis
- Per-part cost calculations
- Annual cost projections based on volume
- Material cost tracking (inserts, separators, handling)
- Weight breakdowns and utilization percentages

###  Truck Optimization
- Calculates maximum boxes per truck
- Computes volume and weight utilization rates
- Estimates fuel costs based on route type
- Tracks CO2 emissions by route segment

###  Secure Access Control
- User authentication with OTP verification
- Admin dashboard for data management
- Rate limiting to prevent abuse
- Email notifications

###  Data Management
- MongoDB integration for persistent storage
- CSV data imports for trucks, locations, and fuel rates
- Automated database cleanup
- Admin tools for data insertion


## 🛠️ Technology Stack

 Component               Technology 
 **Backend Framework**   Flask 3.0.0 
 **Database**            MongoDB 
 **Optimization**        NumPy, Pandas 
 **API Security**        Flask-Limiter 
 **CORS**                flask-cors 
 **Email Service**       SMTP Integration 
 **Data Validation**     Pydantic 
 **Frontend**            Jinja2 Templates, HTML/CSS/JS 
 **Environment Config**  python-dotenv 

## Project Structure

```
packaging_and_logistics_assistant/
├── data/                          # CSV data files
│   ├── fuel.csv                   # Fuel rates by truck and route
│   ├── location.csv               # Location reference data
│   ├── truck_price.csv            # Truck pricing information
│   └── trucks.csv                 # Truck specifications
│
├── src/
│   ├── app.py                     # Flask application entry point
│   │
│   ├── configs/                   # Configuration management
│   │   ├── config.py              # Main config settings
│   │   ├── config.ini             # Config file
│   │   ├── constants.py           # Application constants
│   │   ├── rate_limit.py          # Rate limiting config
│   │   └── __init__.py
│   │
│   ├── models/                    # Data models
│   │   ├── box.py                 # Box type definitions
│   │   ├── trucks.py              # Truck specifications
│   │   ├── fuel_model.py          # Fuel rates data
│   │   ├── location_model.py      # Location data
│   │   ├── price_model.py         # Pricing data
│   │   ├── admin.py               # Admin user model
│   │   ├── contact_us.py          # Contact form model
│   │   ├── inserts.py             # Insert material specs
│   │   ├── separators.py          # Separator specs
│   │   ├── rate_limiter.py        # Rate limit model
│   │   └── __init__.py
│   │
│   ├── controllers/               # Business logic handlers
│   │   ├── recommendation_controller.py  # Box recommendation logic
│   │   ├── truck_optimization_controller.py  # Truck calculations
│   │   └── __init__.py
│   │
│   ├── routes/                    # API endpoints
│   │   ├── home_route.py          # Home page routes
│   │   ├── optimizer_route.py     # Packaging optimization endpoints
│   │   ├── box_route.py           # Box management endpoints
│   │   ├── trucks_route.py        # Truck endpoints
│   │   ├── location_route.py      # Location endpoints
│   │   ├── transport_route.py     # Transportation endpoints
│   │   ├── admin_route.py         # Admin dashboard routes
│   │   ├── contact_route.py       # Contact form routes
│   │   ├── email_route.py         # Email service routes
│   │   ├── insert_route.py        # Insert management routes
│   │   ├── otp_route.py           # OTP verification routes
│   │   └── __init__.py
│   │
│   ├── services/                  # Core services
│   │   ├── mongo.py               # MongoDB connection
│   │   ├── auth.py                # Authentication service
│   │   ├── email_service.py       # Email sending service
│   │   ├── otp_service.py         # OTP generation/verification
│   │   ├── db_cleanup.py          # Database cleanup utilities
│   │   ├── rate_limiter.py        # Rate limiting service
│   │   └── __init__.py
│   │
│   ├── optimizer.py               # Core optimization algorithms
│   ├── visualizations.py          # Data visualization generation
│   ├── setup_admin.py             # Admin setup script
│   │
│   ├── templates/                 # HTML templates
│   │   ├── base.html              # Base template
│   │   ├── index.html             # Home page
│   │   ├── results.html           # Results display
│   │   └── admin/                 # Admin pages
│   │
│   ├── static/                    # Static files
│   │   ├── css/                   # Stylesheets
│   │   ├── js/                    # JavaScript files
│   │   └── images/                # Images
│   │
│   └── utils/                     # Utility functions
│       ├── utils.py               # Common utilities
│       └── api_key.js             # API key management
│
├── deployement/                   # Deployment configuration
│   ├── packaging_and_logistics_assistant_dev.service
│   └── packaging_and_logistics_assistant_prod.service
│
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── structure.txt                  # Directory structure
```


##  Installation & Setup

### Prerequisites
- Python 3.8+
- MongoDB running locally or remote access
- pip package manager

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/packaging_and_logistics_assistant.git
cd packaging_and_logistics_assistant
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Environment Configuration
Create a `.env` file in the root directory:
```env
DATABASE_URL=mongodb://localhost:27017
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
EMAIL_SENDER=your-email@example.com
EMAIL_PASSWORD=your-app-password
```

### Step 5: Run the Application
```bash
python -m src.app
```

The application will be available at `http://127.0.0.1:5002`

### Step 6: Setup Admin User
```bash
python -m src.setup_admin
```


##  Core Algorithms & Pseudocode

### Algorithm 1: Box Recommendation Engine

**Purpose**: Find the most cost-effective and efficient boxes for a given product.

```
FUNCTION recommend_boxes(part_dim, part_weight, stacking_allowed, fragility, 
                         forklift_available, forklift_capacity, annual_parts)
    
    all_viable_options ← EMPTY_LIST
    rejection_log ← EMPTY_DICT
    part_volume ← part_dim.length × part_dim.width × part_dim.height
    
    FOR EACH box IN available_boxes DO
        
        // REJECTION CHECK 1: Volume validation
        IF part_volume > box.volume_limit_per_part THEN
            rejection_log[box.id] ← "Part too large for box"
            CONTINUE
        END IF
        
        // REJECTION CHECK 2: Weight limit validation
        IF part_weight > box.weight_limit_per_part THEN
            rejection_log[box.id] ← "Part too heavy"
            CONTINUE
        END IF
        
        // REJECTION CHECK 3: Fragility support check
        IF NOT supports_fragility(box, fragility) THEN
            rejection_log[box.id] ← "Box doesn't support fragility level"
            CONTINUE
        END IF
        
        // REJECTION CHECK 4: Forklift requirement check
        IF requires_forklift(box) AND NOT forklift_available THEN
            rejection_log[box.id] ← "Requires forklift but none available"
            CONTINUE
        END IF
        
        // REJECTION CHECK 5: Forklift dimension check
        IF forklift_available AND box dimensions exceed forklift capacity THEN
            rejection_log[box.id] ← "Box exceeds forklift dimensions"
            CONTINUE
        END IF
        
        // DESIGN INSERT for this box
        insert ← design_insert_for_box(part_dim, box.internal_dims, fragility, part_weight)
        
        IF insert is NULL or insert.units_per_insert = 0 THEN
            rejection_log[box.id] ← "Part doesn't fit in box"
            CONTINUE
        END IF
        
        // SELECT SEPARATOR based on stacking needs
        separator ← select_separator(box.capacity, stacking_allowed)
        
        // CALCULATE LAYERS and PARTS
        max_layers ← box.height ÷ (insert.height + separator.thickness)
        IF NOT stacking_allowed THEN
            max_layers ← 1
        END IF
        
        actual_layers ← 0
        total_parts ← 0
        current_weight ← 0
        
        FOR layer_num = 1 TO max_layers DO
            layer_insert_weight ← insert.weight × layer_num
            layer_separator_weight ← separator.weight × (layer_num - 1)
            
            IF current_weight + layer_insert_weight + layer_separator_weight > box.capacity THEN
                BREAK  // Can't fit another layer
            END IF
            
            current_weight ← current_weight + layer_insert_weight + layer_separator_weight
            actual_layers ← actual_layers + 1
            
            // Add parts to this layer
            FOR part_num = 1 TO insert.units_per_insert DO
                IF current_weight + part_weight ≤ box.capacity THEN
                    current_weight ← current_weight + part_weight
                    total_parts ← total_parts + 1
                ELSE
                    BREAK
                END IF
            END FOR
        END FOR
        
        // FINAL WEIGHT CHECK
        IF total_parts = 0 THEN
            rejection_log[box.id] ← "Cannot fit any parts"
            CONTINUE
        END IF
        
        // COST CALCULATION
        cost_per_part ← calculate_cost_per_part(box, insert, separator, actual_layers, 
                                               total_parts, part_weight)
        annual_cost ← cost_per_part × annual_parts
        
        // CALCULATE UTILIZATION
        volume_efficiency ← (total_parts × part_volume) / box.volume × 100
        weight_efficiency ← current_weight / box.capacity × 100
        
        // CREATE OPTION RECORD
        option ← {
            box_details: {box_type, dimensions, capacity, total_weight, max_parts, layers},
            insert_details: insert,
            separator_details: separator,
            cost_breakdown: {handling_cost, material_cost, asset_cost},
            cost_per_part: cost_per_part,
            annual_cost: annual_cost,
            utilization: {volume_efficiency, weight_efficiency}
        }
        
        all_viable_options.ADD(option)
        
    END FOR
    
    // SORT by annual cost and weight efficiency
    all_viable_options.SORT_BY(annual_cost ASC, weight_efficiency DESC)
    
    RETURN {
        recommended_box: all_viable_options[0],
        alternatives: all_viable_options[1:5],
        total_options: LENGTH(all_viable_options),
        rejection_log: rejection_log
    }
    
END FUNCTION
```


### Algorithm 2: Insert Design for Box

**Purpose**: Design an optimal protective insert that maximizes parts per box while maintaining safety.

```
FUNCTION design_insert_for_box(part_dim, box_internal_dim, fragility, part_weight, 
                               orientation_restriction)
    
    best_fit ← {
        units_per_insert: 0,
        matrix: (0, 0),
        cell_dims: (0, 0, 0),
        part_orientation: part_dim,
        volume_efficiency: 0
    }
    
    // GET all possible part orientations (L×W×H rotations)
    orientations ← get_all_orientations(part_dim)
    
    IF orientation_restriction is NOT "None" THEN
        orientations ← filter_by_restriction(orientations, orientation_restriction)
    END IF
    
    // TRY each orientation
    FOR EACH orientation (pL, pW, pH) IN orientations DO
        
        // CHECK if part fits vertically in box
        available_height ← box_height - TOP_CLEARANCE
        IF pH > available_height THEN
            CONTINUE
        END IF
        
        // CALCULATE cell dimensions (part + clearance + separator thickness)
        cell_length ← pL + (2 × SIDE_CLEARANCE)
        cell_width ← pW + (2 × SIDE_CLEARANCE)
        
        // CHECK if cell fits in box base
        IF cell_length > box_length OR cell_width > box_width THEN
            CONTINUE
        END IF
        
        // CALCULATE grid arrangement (matrix of parts)
        columns ← (box_length - SEPARATOR_THICKNESS) ÷ (cell_length + SEPARATOR_THICKNESS)
        rows ← (box_width - SEPARATOR_THICKNESS) ÷ (cell_width + SEPARATOR_THICKNESS)
        units_this_orientation ← columns × rows
        
        IF units_this_orientation > 0 THEN
            
            // CALCULATE insert dimensions
            insert_height ← pH + TOP_CLEARANCE
            insert_length ← box_length
            insert_width ← box_width
            
            // CHECK if insert fits in box
            IF insert_height > box_height THEN
                CONTINUE
            END IF
            
            // CALCULATE volume efficiency
            part_volume ← pL × pW × pH
            used_volume ← units_this_orientation × part_volume
            volume_efficiency ← (used_volume / box_volume) × 100
            
            // UPDATE best fit if better efficiency or more units
            IF volume_efficiency > best_fit.volume_efficiency THEN
                best_fit.units_per_insert ← units_this_orientation
                best_fit.matrix ← (columns, rows)
                best_fit.cell_dims ← (cell_length, cell_width, insert_height)
                best_fit.outer_dims ← (insert_length, insert_width, insert_height)
                best_fit.part_orientation ← (pL, pW, pH)
                best_fit.volume_efficiency ← volume_efficiency
            END IF
            
        END IF
        
    END FOR
    
    IF best_fit.units_per_insert = 0 THEN
        RETURN NULL  // No valid orientation found
    END IF
    
    // SELECT material specs based on fragility
    material_specs ← select_material_specs(fragility, best_fit.units_per_insert, 
                                          insert_area)
    
    best_fit.ADD(material_specs)
    
    RETURN best_fit
    
END FUNCTION
```


### Algorithm 3: Truck Utilization Calculator

**Purpose**: Optimize box arrangement in trucks and calculate transportation costs.

```
FUNCTION calculate_truck_utilization(box, truck, distance, route_percentages)
    
    // CALCULATE how many boxes fit in truck
    boxes_length ← truck.length ÷ box.length
    boxes_width ← truck.width ÷ box.width
    boxes_height ← truck.height ÷ box.height
    boxes_per_truck ← boxes_length × boxes_width × boxes_height
    
    // CALCULATE volume utilization
    box_volume ← box.length × box.width × box.height
    truck_volume ← truck.length × truck.width × truck.height
    volume_utilization ← (boxes_per_truck × box_volume) / truck_volume × 100
    
    // CALCULATE weight utilization
    total_box_weight ← boxes_per_truck × box.weight
    weight_utilization ← (total_box_weight / truck.payload_capacity) × 100
    
    // CALCULATE fuel cost
    fuel_cost ← 0
    co2_emission ← 0
    
    FOR EACH route_type IN route_percentages DO
        percentage ← route_percentages[route_type]
        route_distance ← distance × (percentage / 100)
        
        fuel_rate ← FUEL_COST_LOOKUP[truck.name][route_type]
        co2_rate ← CO2_FACTORS[route_type]
        
        fuel_cost ← fuel_cost + (route_distance × fuel_rate)
        co2_emission ← co2_emission + (route_distance × co2_rate)
    END FOR
    
    // CALCULATE handling and asset costs
    handling_cost ← boxes_per_truck × BOX_HANDLING_COST[box.type]
    asset_cost ← boxes_per_truck × box.asset_cost
    
    // CALCULATE total trip cost
    total_trip_cost ← truck.trip_cost + fuel_cost + handling_cost + asset_cost
    
    RETURN {
        boxes_per_truck: boxes_per_truck,
        volume_utilization: volume_utilization,
        weight_utilization: weight_utilization,
        fuel_cost: fuel_cost,
        handling_cost: handling_cost,
        asset_cost: asset_cost,
        total_trip_cost: total_trip_cost,
        co2_emission: co2_emission
    }
    
END FUNCTION
```


### Algorithm 4: Cost Per Part Calculation

**Purpose**: Calculate comprehensive cost breakdown including materials, handling, and asset costs.

```
FUNCTION calculate_cost_per_part(box, insert, separator, layers, total_parts, part_weight)
    
    // CALCULATE weight breakdown
    parts_weight ← total_parts × part_weight
    insert_weight ← insert.weight × layers
    separator_weight ← separator.weight × (layers - 1)
    box_weight ← box.empty_weight
    
    total_weight ← parts_weight + insert_weight + separator_weight + box_weight
    
    weight_breakdown ← {
        parts: parts_weight,
        inserts: insert_weight,
        separators: separator_weight,
        box: box_weight,
        total: total_weight
    }
    
    // CALCULATE material costs
    insert_material_cost ← insert_weight × insert.cost_per_kg
    separator_material_cost ← separator_weight × separator.cost_per_kg
    
    // RETRIEVE fixed costs
    handling_cost ← BOX_HANDLING_COST[box.type]
    asset_cost ← box.asset_cost
    
    // CALCULATE per-box and per-part costs
    total_cost_per_box ← handling_cost + asset_cost + insert_material_cost + 
                        separator_material_cost
    
    cost_per_part ← total_cost_per_box / total_parts
    
    cost_breakdown ← {
        handling_cost_per_box: handling_cost,
        asset_cost_per_box: asset_cost,
        insert_material_cost: insert_material_cost,
        separator_material_cost: separator_material_cost,
        total_cost_per_box: total_cost_per_box,
        cost_per_part: cost_per_part
    }
    
    RETURN cost_per_part, cost_breakdown, weight_breakdown
    
END FUNCTION
```

---

##  API Endpoints

## 1. Master Data APIs

### 1.1 Box List

**Endpoint**: `GET /boxes_list`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/boxes_list`
**Description**: Retrieve the list of available box types.
**cURL**:

```bash
curl -X GET 'https://fitsol-green-packaging-logistic.duckdns.org//boxes_list'
```

### 1.2 Inserts List

**Endpoint**: `GET /inserts_list`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/inserts_list`
**Description**: Get the list of available insert options for packaging.
**cURL**:

```bash
curl -X GET "https://fitsol-green-packaging-logistic.duckdns.org/inserts_list"
```

### 1.3 Location List

**Endpoint**: `GET /location_list`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/location_list`
**Description**: Fetch the list of all source locations.
**cURL**:

```bash
curl -X GET "https://fitsol-green-packaging-logistic.duckdns.org/location_list"
```

### 1.4 Destination List

**Endpoint**: `GET /destination_list`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/destination_list`
**Description**: Get possible destination(s) for a given source.
**Request Payload**:

```json
{
  "source": "NCR"
}
```

**cURL**:

```bash
curl -X GET 'https://fitsol-green-packaging-logistic.duckdns.org/destination_list' \
--header 'Content-Type: application/json' \
--data '{
    "source": "NCR"
}'
```

### 1.5 Truck List (Fields Required)

**Endpoint**: `POST /truck_list`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/truck_list`
**Description**: Retrieve list of trucks filtered by required fields.
**Request Payload**:

```json
{
  "truck_fields_requires": ["name", "container_length", "weight_capacity_tonne", "fuel_type_name"]
}
```

**cURL**:

```bash
curl -X POST 'https://fitsol-green-packaging-logistic.duckdns.org/truck_list_buy_route' \
--header 'Content-Type: application/json' \
--data '{
    "truck_fields_requires": ["name", "container_length", "weight_capacity_tonne", "fuel_type_name"]
}'

### 1.6 Truck List by Source & Destination

**Endpoint**: `POST /truck_list_buy_route`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/truck_list_buy_route`
**Description**: Retrieve trucks available for a specific route (source → destination).
**Request Payload**:

```json
{
  "truck_fields_requires": ["name", "container_length", "weight_capacity_tonne", "fuel_type_name"],
  "source": "NCR",
  "destination": "chennai"
}
```

**cURL**:

```bash
curl -X POST 'https://fitsol-green-packaging-logistic.duckdns.org/truck_list_buy_route' \
--header 'Content-Type: application/json' \
--data '{
    "truck_fields_requires": ["name", "container_length", "weight_capacity_tonne", "fuel_type_name"],
    "source": "NCR",
    "destination": "chennai"
}'
```

## 2. Authentication APIs (OTP)

### 2.1 Get OTP

**Endpoint**: `POST /send-otp`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/send-otp`
**Description**: Send a one-time password (OTP) to the user’s email.
**Request Payload**:

```json
{
  "email": "user@example.com"
}
```

**cURL**:

```bash
curl -X POST 'https://fitsol-green-packaging-logistic.duckdns.org//send-otp' \
--header 'Content-Type: application/json' \
--data-raw '{
    "email": "mukulkirtiverma@gmail.com"
}'
```


### 2.2 Verify OTP

**Endpoint**: `POST /verify-otp`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/verify-otp`
**Description**: Verify the OTP entered by the user.
**Request Payload**:

```json
{
  "email": "admin@fitsol.green",
  "otp": "765432"
}
```

**cURL**:

```bash
curl -X POST 'https://fitsol-green-packaging-logistic.duckdns.org/verify-otp' \
--header 'Content-Type: application/json' \
--data-raw '{
    "email": "admin@fitsol.green",
    "otp": "765432"
}'
```

## 3. Packaging Recommendation APIs

### 3.1 Box Recommendation

**Endpoint**: `POST /recommend`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/recommend`
**Description**: Recommend the best outer box for a given auto part (dimensions, weight, handling).
**Request Payload**:

```json
{
  "autoPartDetails": {
    "length": {"value": 400, "unit": "mm"},
    "width":  {"value": 390, "unit": "mm"},
    "height": {"value": 180, "unit": "mm"},
    "weight": {"value": 4.6, "unit": "kg"},
    "fragility": "Low",
    "annual_parts": 1000
  },
  "handlingDetails": {
    "stackInOuterBox": true,
    "forkliftUsed": true,
    "forkliftConstraints": {
      "capacity": {"value": 100000, "unit": "kg"},
      "maxLength": {"value": 100000, "unit": "mm"},
      "maxWidth": {"value": 100000, "unit": "mm"},
      "maxHeight": {"value": 100000, "unit": "mm"}
    },
    "orientationRestriction": []
  },
  "user_email": "onkar.madan@fitsol.green"
}
```

**cURL**:

```bash
curl -X POST 'https://fitsol-green-packaging-logistic.duckdns.org//recommend' \
--header 'Content-Type: application/json' \
--data-raw '{
    "autoPartDetails": {
      "length": {
        "value": 400,
        "unit": "mm"
      },
      "width": {
        "value": 390,
        "unit": "mm"
      },
      "height": {
        "value": 180,
        "unit": "mm"
      },
      "weight": {
        "value": 4.6,
        "unit": "kg"
      },
      "fragility": "Low",
      "annual_parts": 1000
    },
    "handlingDetails": {
      "stackInOuterBox": true,
      "forkliftUsed": true,
      "forkliftConstraints": {
        "capacity": {
          "value": 100000,
          "unit": "kg"
        },
        "maxLength": {
          "value": 100000,
          "unit": "mm"
        },
        "maxWidth": {
          "value": 100000,
          "unit": "mm"
        },
        "maxHeight": {
          "value": 100000,
          "unit": "mm"
        }
      },
      "orientationRestriction": []
    },
    "user_email": "onkar.madan@fitsol.green"

  }'
```


### 3.2 Insert Design

**Endpoint**: `POST /insert_design`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/insert_design`
**Description**: Generate the best insert/separator design based on current box, part details, handling, and packaging.
**Request Payload**:

```json
{
  "job_id": "941d8432-d81c-4695-bd4e-96bdd3aba6a4",
  "autoPartDetails": {
    "length": {"value": 400, "unit": "mm"},
    "width":  {"value": 390, "unit": "mm"},
    "height": {"value": 180, "unit": "mm"},
    "weight": {"value": 4.6, "unit": "kg"},
    "fragility": "Low",
    "annual_parts": 50000
  },
  "is_custom_box": false,
  "box": {
    "asset_cost": 10000,
    "box_handling_cost": 75,
    "box_inner_volume": 604800000,
    "box_type": "PLS",
    "capacity_kg": 501,
    "co2_emissions_tCO2e": 78.0,
    "dims": [1200,1000,1100],
    "empty_weight_kg": 39.0,
    "folding_dim": [1200,1000,250],
    "image": "images/box/pls.jpg",
    "internal_dims": [1120,920,890],
    "lid_cost": 0.0,
    "lid_dim": [1200,1000],
    "lid_weight": 0.0,
    "required_forklift": "yes",
    "volume_limit_per_part": 147200000,
    "weight_limit_per_part_kg": 250
  },
  "handlingDetails": {
    "stackInOuterBox": true,
    "forkliftUsed": true,
    "forkliftConstraints": {
      "capacity": {"value": 1000, "unit": "kg"},
      "maxLength": {"value": 1600, "unit": "mm"},
      "maxWidth": {"value": 1300, "unit": "mm"},
      "maxHeight": {"value": 2000, "unit": "mm"}
    },
    "orientationRestriction": ["Height Standing","Width Standing"]
  },
  "currentPackagingDetails": {
    "boxType": "Crate",
    "currentAutopartsPerBox": 24,
    "externalDimensions": {
      "length": {"value": 2500, "unit": "mm"},
      "width":  {"value": 3500, "unit": "mm"},
      "height": {"value": 2400, "unit": "mm"}
    },
    "internalDimensions": {
      "length": {"value": 2000, "unit": "mm"},
      "width":  {"value": 3000, "unit": "mm"},
      "height": {"value": 2200, "unit": "mm"}
    },
    "payloadLimit": {"value": 7600, "unit": "kg"},
    "foldability": 0.5
  }
}
```

**cURL**:

```bash
curl -X POST 'https://fitsol-green-packaging-logistic.duckdns.org//insert_design' \
--header 'Content-Type: application/json' \
--data '{
  "job_id": "941d8432-d81c-4695-bd4e-96bdd3aba6a4",
  "autoPartDetails": {
    "length": {
      "value": 400,
      "unit": "mm"
    },
    "width": {
      "value": 390,
      "unit": "mm"
    },
    "height": {
      "value": 180,
      "unit": "mm"
    },
    "weight": {
      "value": 4.6,
      "unit": "kg"
    },
    "fragility": "Low",
    "annual_parts": 50000
  },
  "is_custom_box": false,
  "box": {
                "asset_cost": 10000,
                "box_handling_cost": 75,
                "box_inner_volume": 604800000,
                "box_type": "PLS",
                "capacity_kg": 501,
                "co2_emissions_tCO2e": 78.0,
                "dims": [
                    1200,
                    1000,
                    1100
                ],
                "empty_weight_kg": 39.0,
                "folding_dim": [
                    1200,
                    1000,
                    250
                ],
                "image": "images/box/pls.jpg",
                "internal_dims": [
                    1120,
                    920,
                    890
                ],
                "lid_cost": 0.0,
                "lid_dim": [
                    1200,
                    1000
                ],
                "lid_weight": 0.0,
                "required_forklift": "yes",
                "volume_limit_per_part": 147200000,
                "weight_limit_per_part_kg": 250
            },
  "handlingDetails": {
    "stackInOuterBox": true,
    "forkliftUsed": true,
    "forkliftConstraints": {
      "capacity": {
        "value": 1000,  
        "unit": "kg"
      },
      "maxLength": {
        "value": 1600,   
        "unit": "mm"
      },
      "maxWidth": {
        "value": 1300,  
        "unit": "mm"
      },
      "maxHeight": {
        "value": 2000,   
        "unit": "mm"
      }
    },
    "orientationRestriction": ["Height Standing", "Width Standing"]
  },
  "currentPackagingDetails": {
    "boxType": "Crate",
    "currentAutopartsPerBox": 24,
    "externalDimensions": {
      "length": {
        "value": 2500,
        "unit": "mm"
      },
      "width": {
        "value": 3500,
        "unit": "mm"
      },
      "height": {
        "value": 2400,
        "unit": "mm"
      }
    },
    "internalDimensions": {
      "length": {
        "value": 2000,
        "unit": "mm"
      },
      "width": {
        "value": 3000,
        "unit": "mm"
      },
      "height": {
        "value": 2200,
        "unit": "mm"
      }
    },
    "payloadLimit": {
      "value": 7600,
      "unit": "kg"
    },
    "foldability": 0.5
  }
}'
```


## 4. Communication APIs

### 4.1 Contact Us

**Endpoint**: `POST /contact_us`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/contact_us`
**Description**: Submit a contact or feedback form.
**Request Payload**:

```json
{
  "name": "John Doe",
  "company_name": "Tech Innovations Ltd.",
  "email_id": "john.doe@example.com",
  "phone_no": "+91-9876543210",
  "message": "I would like to know more about your services.",
  "status": "new",
  "created_at": "2025-10-11T11:00:00Z",
  "updated_at": "2025-10-11T11:00:00Z"
}
```

**cURL**:

```bash
curl -X POST 'https://fitsol-green-packaging-logistic.duckdns.org//contact_us' \
--header 'Content-Type: application/json' \
--data-raw '{
  "name": "John Doe",
  "company_name": "Tech Innovations Ltd.",
  "email_id": "john.doe@example.com",
  "phone_no": "+91-9876543210",
  "message": "I would like to know more about your services.",
  "status": "new",
  "created_at": "2025-10-11T11:00:00Z",
  "updated_at": "2025-10-11T11:00:00Z"
}
'
```

### 4.2 Send Report (Protected API)

**Endpoint**: `POST /send-report`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/send-report`
**Description**: Send the packaging report file via email. Requires API key.
**Headers**:

```
X-API-Key: <your_api_key>
```

**Body**: multipart/form-data

* `file`: attachment
* `job_id`: job identifier
* `X-API-Key`: same as header (repeat)
  **cURL**:

```bash
curl -X POST https://fitsol-green-packaging-logistic.duckdns.org//send-report' \
--header 'X-API-Key: ABCD(demo key)' \
--form 'file=@"postman-cloud:///1f0946a4-0d1c-4960-921c-fe489c5e10ad"' \
--form 'job_id="746891c7-d396-4ae2-8269-4af4e953feab"' \
--form 'X-API-Key="ABCD(demo key)"'
```


## 5. Logistics Optimization API

### 5.1 Truck Load Optimization

**Endpoint**: `POST /optimize_truck_load`
**URL**: `https://fitsol-green-packaging-logistic.duckdns.org/optimize_truck_load`
**Description**: Optimize loading of boxes in trucks given parts, box specs, route and cost details.
**Request Payload** (simplified excerpt):

```json
{
  "job_id": "044a414a-e518-4690-9729-d2b8f81a3e80",
  "autoPartDetails": {
    "length": {"value":500,"unit":"mm"},
    "width": {"value":400,"unit":"mm"},
    "height":{"value":300,"unit":"mm"},
    "weight":{"value":18.75,"unit":"kg"},
    "fragility":"Medium",
    "annual_parts":216000
  },
  "handlingDetails": {
    "stackInOuterBox": true,
    "forkliftUsed": false,
    "orientationRestriction": []
  },
  "user_email": "divyanshu.gupta@fitsol.green",
  "user_mobile": 7900793044,
  "recommendedOuterBox": {
    "box": {
      "box_type":"PLS",
      "dims":[1155,795,1040],
      "internal_dims":[1090,730,830],
      "capacity_kg":850,
      "empty_weight_kg":38,
      "asset_cost":5000,
      "weight_limit_per_part_kg":425,
      "required_forklift":"yes",
      "box_inner_volume":645408000,
      "volume_limit_per_part":322704000,
      "lid_cost":513,
      "lid_dim":[1155,795],
      "lid_weight":5.13,
      "folding_dim":[[1155,795,3151.5151515151515]],
      "box_handling_cost":75,
      "co2_emissions_tCO2e":76,
      "image":"https://fitsol-green-packaging-logistic.duckdns.org/static/images/box/pls.jpg"
    },
    "total_parts_in_box":8,
    "total_weight":50.10832,
    "parts_per_full_layer":4,
    "layers":2,
    "cost_per_part":800.0578,
    "insert_details": {"type":"Polypropylene","thickness":5,"gsm":900}
  },
  "logisticsDetails": {
    "routeDetails": {
      "sourceCity":"NCR",
      "destinationCity":"Chennai",
      "currentTruckType":"TATA ACE"
    },
    "shipmentDetails": {
      "requiredQuantityAtOEM":{"value":5000,"unit":"weekly"},
      "currentNumberOfShipments":{"value":5,"unit":"weekly"},
      "currentTotalBoxesPerShipment":{"value":5000},
      "currentQuantityOfAutopartsPerShipment":{"value":5000},
      "currentSingleShipmentCost":{"value":5000,"currency":"INR"}
    }
  }
}
```

**cURL**:

```bash
curl -X POST "https://fitsol-green-packaging-logistic.duckdns.org/optimize_truck_load" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "044a414a-e518-4690-9729-d2b8f81a3e80",
    "autoPartDetails": {
      "length": {"value":500,"unit":"mm"},
      "width": {"value":400,"unit":"mm"},
      "height":{"value":300,"unit":"mm"},
      "weight":{"value":18.75,"unit":"kg"},
      "fragility":"Medium",
      "annual_parts":216000
    },
    "handlingDetails": {
      "stackInOuterBox": true,
      "forkliftUsed": false,
      "orientationRestriction": []
    },
    "user_email": "divyanshu.gupta@fitsol.green",
    "user_mobile": 7900793044,
    "recommendedOuterBox": {
      "box": {
        "box_type":"PLS",
        "dims":[1155,795,1040],
        "internal_dims":[1090,730,830],
        "capacity_kg":850,
        "empty_weight_kg":38,
        "asset_cost":5000,
        "weight_limit_per_part_kg":425,
        "required_forklift":"yes",
        "box_inner_volume":645408000,
        "volume_limit_per_part":322704000,
        "lid_cost":513,
        "lid_dim":[1155,795],
        "lid_weight":5.13,
        "folding_dim":[[1155,795,3151.5151515151515]],
        "box_handling_cost":75,
        "co2_emissions_tCO2e":76,
        "image":"https://fitsol-green-packaging-logistic.duckdns.org/static/images/box/pls.jpg"
      },
      "total_parts_in_box":8,
      "total_weight":50.10832,
      "parts_per_full_layer":4,
      "layers":2,
      "cost_per_part":800.0578,
      "insert_details": {"type":"Polypropylene","thickness":5,"gsm":900}
    },
    "logisticsDetails": {
      "routeDetails": {
        "sourceCity":"NCR",
        "destinationCity":"Chennai",
        "currentTruckType":"TATA ACE"
      },
      "shipmentDetails": {
        "requiredQuantityAtOEM":{"value":5000,"unit":"weekly"},
        "currentNumberOfShipments":{"value":5,"unit":"weekly"},
        "currentTotalBoxesPerShipment":{"value":5000},
        "currentQuantityOfAutopartsPerShipment":{"value":5000},
        "currentSingleShipmentCost":{"value":5000,"currency":"INR"}
      }
    }
  }'
```

---

## 🚀 Deployment

### Using Systemd (Linux)

Development deployment:
```bash
sudo cp deployement/packaging_and_logistics_assistant_dev.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start packaging_and_logistics_assistant_dev
sudo systemctl enable packaging_and_logistics_assistant_dev
```

Production deployment:
```bash
sudo cp deployement/packaging_and_logistics_assistant_prod.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start packaging_and_logistics_assistant_prod
sudo systemctl enable packaging_and_logistics_assistant_prod
```

Check status:
```bash
sudo systemctl status packaging_and_logistics_assistant_prod
```

---

###


## Usage Example

### 1. Get Box Recommendations
```bash
curl -X POST http://localhost:5002/api/optimize \
  -H "Content-Type: application/json" \
  -d '{
    "part_dimensions": [100, 50, 30],
    "part_weight": 2.5,
    "fragility": "medium",
    "stacking_allowed": true,
    "annual_parts": 10000,
    "forklift_available": true,
    "forklift_capacity": 500
  }'
```

### 2. Calculate Truck Utilization
```bash
curl -X POST http://localhost:5002/api/trucks/utilization \
  -H "Content-Type: application/json" \
  -d '{
    "truck_id": "truck_001",
    "box_type": "standard_box",
    "distance": 500,
    "route_percentages": {
      "highway": 70,
      "city": 20,
      "rural": 10
    }
  }'
```

---

##  Security Features

- **Rate Limiting**: Prevents API abuse with configurable request limits
- **OTP Verification**: Two-factor authentication for sensitive operations
- **CORS Protection**: Restricted cross-origin access
- **Environment Variables**: Sensitive data stored securely
- **Admin Authentication**: Requires login for admin operations
- **Input Validation**: Pydantic models validate all inputs

---

## Troubleshooting

### MongoDB Connection Issues
```bash
# Check if MongoDB is running
mongod --version

# Start MongoDB
mongod

# Check connection in logs
tail -f logs/app.log
```

### Port Already in Use
```bash
# Change port in app.py or use:
python -m src.app --port 5003
```

### Missing Dependencies
```bash
pip install --upgrade -r requirements.txt
```

---

## 📝Configuration

Edit `src/configs/constants.py` to customize:
- Box handling costs
- Separator materials and weights
- Clearance requirements
- Fuel costs by route type
- CO2 emission factors

Edit `src/configs/rate_limit.py` for rate limiting rules.


## Acknowledgments

Built with Flask, MongoDB, NumPy, and Pandas for intelligent packaging and logistics optimization.


