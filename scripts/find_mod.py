import requests
import itertools

found = False
# We want sum to be just above 25 (which is 5*5=25) to creep into moderate, but not cross strongly.
for combo in itertools.product([4, 5, 6, 7], repeat=5):
    c, d, i, w, l = combo
    if sum(combo) < 25 or sum(combo) > 28: continue
    
    data = {'data': {'CoastalVulnerability': c, 'DamsQuality': 16-d, 'DeterioratingInfrastructure': i, 'Watersheds': 16-w, 'Landslides': l}}
    prob = requests.post('http://127.0.0.1:5000/predict/flood', json=data).json()['probability']
    if 0.30 <= prob < 0.60:
        print(f"MODERATE FOUND: Coastal={c}, DamsQuality={16-d}, Infra={i}, Watersheds={16-w}, Landslides={l}, prob: {prob}")
        found = True
        break

if not found: print("No integer combination works.")
