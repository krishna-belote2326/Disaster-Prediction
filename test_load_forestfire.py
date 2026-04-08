import joblib
try:
    model = joblib.load('models/forestfire_model.pkl')
    print('Model loaded successfully.')
except Exception as e:
    import traceback
    traceback.print_exc()
