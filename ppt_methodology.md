# Main Objective

* **Proactive Early Warning:** Develop an accessible, AI-driven early warning system to predict the real-time likelihood of natural disasters (Flood, Earthquake, Forest Fire, Landslide, Tsunami).
* **Actionable Insights:** Translate complex environmental and geographical data into easily understandable probability scores and direct risk categorizations (Low to Very High).
* **Rapid Decision-Making:** Empower individuals and authorities with instant, location-based risk assessments to facilitate timely evacuation planning and emergency response.

---

# Methodology

* **Data Processing:** Collected historical disaster datasets, resolved missing data, and normalized numerical features using `StandardScaler` to remove bias.
* **Model Selection:** Implemented **Random Forest Classifiers** (Earthquake, Landslide, Tsunami) for geographical data and **Gradient Boosting** (Forest Fire) for complex meteorological patterns.
* **Training & Optimization:** Utilized an 80/20 train-test split combined with stratified sampling and dynamic class balancing (`class_weight='balanced'`) to prevent majority-class dominance.
* **System Architecture:** Deployed a **Flask REST API** backend to handle rapid model inference and a modern **React + Vite** frontend to provide an interactive, map-integrated user dashboard.
* **Real-time Inference:** Geolocation and environmental user inputs instantly pass through the ML pipeline to return continuous probability scores categorized into direct Risk Levels (Low to Very High).
