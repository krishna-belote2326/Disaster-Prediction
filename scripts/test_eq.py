import requests

mod_payload = {
    'data': {
        'magnitude': 5.5,
        'cdi': 5,
        'mmi': 5,
        'sig': 450,
        'nst': 50,
        'dmin': 5.0,
        'gap': 100,
        'depth': 50,
        'latitude': 34.0,
        'longitude': -118.0
    }
}

high_payload = {
    'data': {
        'magnitude': 7.4,
        'cdi': 8,
        'mmi': 8,
        'sig': 1200,
        'nst': 150,
        'dmin': 1.5,
        'gap': 45,
        'depth': 15,
        'latitude': 35.0,
        'longitude': -118.0
    }
}

print("MODERATE TEST:", requests.post('http://127.0.0.1:5000/predict/earthquake', json=mod_payload).json())
print("HIGH TEST:", requests.post('http://127.0.0.1:5000/predict/earthquake', json=high_payload).json())
