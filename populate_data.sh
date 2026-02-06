#!/bin/bash

# Ensure dot is used for decimals regardless of system locale
export LC_NUMERIC=C

# Base URL
URL="http://localhost:8000/ingest"

# Function to generate a random float
rand_float() {
    awk -v min=$1 -v max=$2 'BEGIN{srand(); print min+rand()*(max-min)}'
}

# Buildings
BUILDINGS=("building-1" "building-2" "building-3")

# Initialize counters
declare -A ENERGY_MAP
declare -A WATER_MAP
for b in "${BUILDINGS[@]}"; do ENERGY_MAP[$b]=$(rand_float 5000 15000); WATER_MAP[$b]=$(rand_float 1000 5000); done

# Start 24 hours ago, 15 min intervals
START=$(date -d "24 hours ago" +%s)
END=$(date +%s)
STEP=900

curr=$START

echo "Generating data for: ${BUILDINGS[*]}"

while [ $curr -le $END ]; do
    TS=$(date -u -d @$curr +"%Y-%m-%dT%H:%M:%SZ")
    
    for b in "${BUILDINGS[@]}"; do
        # 1. Energy (Cumulative)
        INC=$(rand_float 0.5 2.5)
        VAL=${ENERGY_MAP[$b]}
        NEW_VAL=$(awk "BEGIN {print $VAL + $INC}")
        ENERGY_MAP[$b]=$NEW_VAL
        curl -s -X POST "$URL" -H 'Content-Type: application/json' \
            -d "{\"building_id\": \"$b\", \"device_id\": \"elec-01\", \"timestamp\": \"$TS\", \"metric_name\": \"energy_kwh\", \"value\": $NEW_VAL, \"unit\": \"kWh\"}" > /dev/null

        # 2. Water (Cumulative)
        INC=$(rand_float 0.01 0.1)
        VAL=${WATER_MAP[$b]}
        NEW_VAL=$(awk "BEGIN {print $VAL + $INC}")
        WATER_MAP[$b]=$NEW_VAL
        curl -s -X POST "$URL" -H 'Content-Type: application/json' \
            -d "{\"building_id\": \"$b\", \"device_id\": \"water-01\", \"timestamp\": \"$TS\", \"metric_name\": \"water_m3\", \"value\": $NEW_VAL, \"unit\": \"m3\"}" > /dev/null

        # 3. Temperature (Gauge)
        TEMP=$(rand_float 18.0 24.0)
        curl -s -X POST "$URL" -H 'Content-Type: application/json' \
            -d "{\"building_id\": \"$b\", \"device_id\": \"temp-01\", \"timestamp\": \"$TS\", \"metric_name\": \"temperature_c\", \"value\": $TEMP, \"unit\": \"C\"}" > /dev/null

        # 4. Voltage (Gauge)
        VOLT=$(rand_float 220.0 240.0)
        curl -s -X POST "$URL" -H 'Content-Type: application/json' \
            -d "{\"building_id\": \"$b\", \"device_id\": \"volt-01\", \"timestamp\": \"$TS\", \"metric_name\": \"voltage_v\", \"value\": $VOLT, \"unit\": \"V\"}" > /dev/null
    done

    curr=$((curr + STEP))
    echo -ne "Populating: $TS \r"
done

echo -e "\nDone! Refresh the dashboard at http://localhost:8080"