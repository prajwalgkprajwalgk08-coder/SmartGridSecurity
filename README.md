# Cyber Security in Power Systems Using Meta-Heuristic and Deep Learning Algorithms

A Flask web application that detects threats and faults in smart grids. An operator enters 12 grid measurements, and a trained XGBoost model returns the predicted condition, confidence, risk level and recommended actions.

## Features

- User registration and login, with bcrypt password hashing and CSRF protection on web forms
- Threat prediction with confidence score
- Risk classification (High / Medium / Low)
- Recommendations for each prediction
- Per-user prediction history, with delete
- JSON prediction endpoint (login required)

## Detected Conditions

Examples by risk level:

| Risk | Conditions |
|---|---|
| High | Cyber Attack, DDoS Attack, Line Fault, Equipment Failure |
| Medium | Overload, Power Theft, Voltage Sag, Voltage Swell |
| Low | Normal Operation, Maintenance |

## Tech Stack

- **Backend:** Python, Flask, Flask-Login, Flask-Bcrypt, Flask-WTF
- **Database:** MongoDB (Flask-PyMongo)
- **Machine learning:** XGBoost, pandas, NumPy, joblib
- **Frontend:** Flask HTML templates

## Input Parameters

Time (s), Voltage (V), Current (A), Active Power (kW), Reactive Power (kVAR), Power Factor, Frequency (Hz), Breaker Status, Relay Status, Tap Position, Temperature (°C), Harmonic Distortion (%)

## Project Structure

```
├── app.py                        # Routes and app setup
├── config.py                     # Configuration
├── models.py                     # User and Prediction models
├── utils.py                      # Prediction, risk level, recommendations
├── training/
│   └── best_smartgrid_model.pkl  # Model, scaler and label encoder
└── templates/                    # HTML pages
```

## Getting Started

**Prerequisites:** Python 3 and a running MongoDB instance.

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install flask flask-pymongo flask-login flask-bcrypt flask-wtf xgboost scikit-learn pandas numpy joblib
```

Set `SECRET_KEY` and `MONGO_URI` in `config.py`, then run:

```bash
python app.py
```

Open http://localhost:5000, register, log in and go to the prediction page.

> The app runs with `debug=True` on `0.0.0.0`. Turn debug mode off before exposing it on a network.

## API

`POST /api/predict` (requires a logged-in session)

```json
{
  "Time(s)": 10,
  "Voltage(V)": 230,
  "Current(A)": 15,
  "Active_Power(kW)": 3.2,
  "Reactive_Power(kVAR)": 1.1,
  "Power_Factor": 0.95,
  "Frequency(Hz)": 50,
  "Breaker_Status": 1,
  "Relay_Status": 0,
  "Tap_Position": 5,
  "Temperature(°C)": 35,
  "Harmonic_Distortion(%)": 2.5
}
```

## Limitations

- Measurements are entered manually; there is no live sensor connection.
- Predictions depend on the quality of the training data.
- Attack types absent from the training data cannot be reliably detected.

## Future Scope

- Smart meter and sensor integration
- Larger, more diverse datasets
- LSTM, GRU or CNN models
- Advanced meta-heuristic optimization (such as PSO or GWO)

## Author

**prajwal gk**, MCA, East Point College of Higher Education, Bangalore
