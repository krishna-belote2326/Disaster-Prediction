import requests

payloads = {
    'Low': {
        'Rainfall_mm': 20, 'Slope_Angle': 10, 'Soil_Saturation': 20,
        'Vegetation_Cover': 80, 'Earthquake_Activity': 0, 'Proximity_to_Water': 800,
        'Soil_Type_Gravel': 0, 'Soil_Type_Sand': 0, 'Soil_Type_Silt': 0
    },
    'Moderate': {
        'Rainfall_mm': 120, 'Slope_Angle': 28, 'Soil_Saturation': 55,
        'Vegetation_Cover': 40, 'Earthquake_Activity': 0, 'Proximity_to_Water': 300,
        'Soil_Type_Gravel': 0, 'Soil_Type_Sand': 1, 'Soil_Type_Silt': 0
    },
    'High': {
        'Rainfall_mm': 250, 'Slope_Angle': 45, 'Soil_Saturation': 80,
        'Vegetation_Cover': 15, 'Earthquake_Activity': 1, 'Proximity_to_Water': 80,
        'Soil_Type_Gravel': 0, 'Soil_Type_Sand': 0, 'Soil_Type_Silt': 1
    },
    'Very High': {
        'Rainfall_mm': 395, 'Slope_Angle': 78, 'Soil_Saturation': 98,
        'Vegetation_Cover': 2, 'Earthquake_Activity': 1, 'Proximity_to_Water': 10,
        'Soil_Type_Gravel': 0, 'Soil_Type_Sand': 0, 'Soil_Type_Silt': 1
    }
}

lines = []
for label, data in payloads.items():
    r = requests.post('http://127.0.0.1:5000/predict/landslide_v2', json={'data': data}).json()
    lines.append(f"[{label}] predicted={r.get('risk_level')} prob={r.get('probability')}")
    print(f"[{label}] predicted={r.get('risk_level')} prob={r.get('probability')}")

with open('lsv2_out.txt', 'w') as f:
    f.write('\n'.join(lines))
