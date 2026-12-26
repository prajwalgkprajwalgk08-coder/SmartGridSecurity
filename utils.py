import joblib
import pandas as pd
import numpy as np
import os

# Load the trained model
MODEL_PATH = os.path.join(os.path.dirname(__file__), './training/best_smartgrid_model.pkl')

def load_model():
    """Load the trained model, scaler, and label encoder"""
    try:
        model, scaler, label_encoder = joblib.load(MODEL_PATH)
        return model, scaler, label_encoder
    except FileNotFoundError:
        print(f"Model file not found at {MODEL_PATH}")
        return None, None, None

def make_prediction(input_data):
    """Make a prediction using the loaded model"""
    model, scaler, label_encoder = load_model()
    
    if model is None:
        return {
            'prediction': 'Model Not Available',
            'confidence': 0,
            'risk_level': 'Unknown',
            'probabilities': {}
        }
    
    # Create DataFrame from input
    df = pd.DataFrame([input_data])
    
    # Scale the input
    scaled_input = scaler.transform(df)
    
    # Make prediction
    prediction = model.predict(scaled_input)
    prediction_proba = model.predict_proba(scaled_input)
    
    # Get the predicted label
    predicted_label = label_encoder.inverse_transform(prediction)[0]
    
    # Get confidence (max probability)
    confidence = float(np.max(prediction_proba) * 100)
    
    # Get all class probabilities
    classes = label_encoder.classes_
    probabilities = {str(cls): float(prob * 100) for cls, prob in zip(classes, prediction_proba[0])}
    
    # Determine risk level based on prediction
    risk_level = get_risk_level(predicted_label)
    
    return {
        'prediction': predicted_label,
        'confidence': round(confidence, 2),
        'risk_level': risk_level,
        'probabilities': probabilities
    }

def get_risk_level(prediction):
    """Determine risk level based on prediction"""
    high_risk = ['Cyber Attack', 'Line Fault', 'Equipment Failure', 'DDoS Attack', 
                 'Man-in-the-Middle', 'Replay Attack', 'False Data Injection']
    medium_risk = ['Overload', 'Power Theft', 'Voltage Sag', 'Voltage Swell', 
                   'Harmonic Distortion', 'Frequency Deviation']
    low_risk = ['Normal', 'Normal Operation', 'Maintenance']
    
    if any(risk in prediction for risk in high_risk):
        return 'High'
    elif any(risk in prediction for risk in medium_risk):
        return 'Medium'
    elif any(risk in prediction for risk in low_risk):
        return 'Low'
    else:
        return 'Medium'

def get_recommendations(prediction, risk_level, input_data):
    """Generate recommendations based on prediction and risk level"""
    recommendations = {
        'general': [],
        'immediate_actions': [],
        'preventive_measures': [],
        'monitoring_suggestions': []
    }
    
    # High Risk Recommendations
    if risk_level == 'High':
        recommendations['immediate_actions'] = [
            {
                'title': 'Activate Emergency Protocols',
                'description': 'Immediately initiate emergency response procedures and alert the security operations center.',
                'priority': 'Critical',
                'icon': 'https://img.icons8.com/fluency/48/high-priority.png'
            },
            {
                'title': 'Isolate Affected Systems',
                'description': 'Disconnect potentially compromised grid segments to prevent cascade failures.',
                'priority': 'Critical',
                'icon': 'https://img.icons8.com/fluency/48/disconnected.png'
            },
            {
                'title': 'Enable Backup Power Systems',
                'description': 'Activate redundant power sources and ensure critical infrastructure remains operational.',
                'priority': 'High',
                'icon': 'https://img.icons8.com/fluency/48/battery-level.png'
            }
        ]
        recommendations['preventive_measures'] = [
            {
                'title': 'Security Audit',
                'description': 'Conduct comprehensive security audit of all connected devices and network infrastructure.',
                'priority': 'High',
                'icon': 'https://img.icons8.com/fluency/48/security-checked.png'
            },
            {
                'title': 'Update Firmware',
                'description': 'Ensure all smart grid devices have the latest security patches and firmware updates.',
                'priority': 'High',
                'icon': 'https://img.icons8.com/fluency/48/installing-updates.png'
            },
            {
                'title': 'Enhance Encryption',
                'description': 'Implement stronger encryption protocols for all grid communications.',
                'priority': 'Medium',
                'icon': 'https://img.icons8.com/fluency/48/lock-2.png'
            }
        ]
    
    # Medium Risk Recommendations
    elif risk_level == 'Medium':
        recommendations['immediate_actions'] = [
            {
                'title': 'Increase Monitoring Frequency',
                'description': 'Enhance real-time monitoring of affected grid parameters.',
                'priority': 'Medium',
                'icon': 'https://img.icons8.com/fluency/48/monitor.png'
            },
            {
                'title': 'Alert Maintenance Team',
                'description': 'Notify the maintenance team for potential inspection and intervention.',
                'priority': 'Medium',
                'icon': 'https://img.icons8.com/fluency/48/appointment-reminders.png'
            }
        ]
        recommendations['preventive_measures'] = [
            {
                'title': 'Load Balancing',
                'description': 'Redistribute power load across the grid to prevent overloading.',
                'priority': 'Medium',
                'icon': 'https://img.icons8.com/fluency/48/scales.png'
            },
            {
                'title': 'Equipment Inspection',
                'description': 'Schedule routine inspection of transformers, breakers, and relays.',
                'priority': 'Medium',
                'icon': 'https://img.icons8.com/fluency/48/maintenance.png'
            },
            {
                'title': 'Power Quality Analysis',
                'description': 'Conduct detailed power quality analysis to identify harmonic issues.',
                'priority': 'Low',
                'icon': 'https://img.icons8.com/fluency/48/combo-chart.png'
            }
        ]
    
    # Low Risk Recommendations
    else:
        recommendations['immediate_actions'] = [
            {
                'title': 'Continue Normal Operations',
                'description': 'System is operating within normal parameters. Maintain standard monitoring.',
                'priority': 'Low',
                'icon': 'https://img.icons8.com/fluency/48/ok.png'
            }
        ]
        recommendations['preventive_measures'] = [
            {
                'title': 'Regular Maintenance',
                'description': 'Continue with scheduled preventive maintenance routines.',
                'priority': 'Low',
                'icon': 'https://img.icons8.com/fluency/48/wrench.png'
            },
            {
                'title': 'Performance Optimization',
                'description': 'Look for opportunities to optimize grid efficiency and reduce losses.',
                'priority': 'Low',
                'icon': 'https://img.icons8.com/fluency/48/improvement.png'
            }
        ]
    
    # Parameter-specific recommendations
    if input_data.get('Harmonic_Distortion(%)', 0) > 3:
        recommendations['monitoring_suggestions'].append({
            'title': 'Harmonic Filter Installation',
            'description': f'Harmonic distortion at {input_data.get("Harmonic_Distortion(%)", 0)}% exceeds recommended levels. Consider installing harmonic filters.',
            'priority': 'Medium',
            'icon': 'https://img.icons8.com/fluency/48/electrical.png'
        })
    
    if input_data.get('Power_Factor', 1) < 0.92:
        recommendations['monitoring_suggestions'].append({
            'title': 'Power Factor Correction',
            'description': f'Power factor at {input_data.get("Power_Factor", 0)} is below optimal. Install capacitor banks for correction.',
            'priority': 'Medium',
            'icon': 'https://img.icons8.com/fluency/48/capacitor.png'
        })
    
    if input_data.get('Temperature(°C)', 0) > 55:
        recommendations['monitoring_suggestions'].append({
            'title': 'Cooling System Check',
            'description': f'Temperature at {input_data.get("Temperature(°C)", 0)}°C is elevated. Inspect cooling systems and ventilation.',
            'priority': 'High',
            'icon': 'https://img.icons8.com/fluency/48/temperature.png'
        })
    
    if input_data.get('Frequency(Hz)', 50) < 49.5 or input_data.get('Frequency(Hz)', 50) > 50.5:
        recommendations['monitoring_suggestions'].append({
            'title': 'Frequency Regulation',
            'description': f'Frequency at {input_data.get("Frequency(Hz)", 0)} Hz is outside normal range. Check generator governors and load balance.',
            'priority': 'High',
            'icon': 'https://img.icons8.com/fluency/48/sine.png'
        })
    
    # General recommendations
    recommendations['general'] = [
        {
            'title': 'Documentation',
            'description': 'Document this event for future analysis and pattern recognition.',
            'priority': 'Low',
            'icon': 'https://img.icons8.com/fluency/48/document.png'
        },
        {
            'title': 'Staff Training',
            'description': 'Ensure all personnel are trained on response procedures for this type of event.',
            'priority': 'Low',
            'icon': 'https://img.icons8.com/fluency/48/training.png'
        },
        {
            'title': 'System Backup',
            'description': 'Verify that all system backups are current and recovery procedures are tested.',
            'priority': 'Medium',
            'icon': 'https://img.icons8.com/fluency/48/cloud-backup-restore.png'
        }
    ]
    
    return recommendations

def get_risk_color(risk_level):
    """Get color code for risk level"""
    colors = {
        'High': '#e74c3c',
        'Medium': '#f39c12',
        'Low': '#27ae60',
        'Unknown': '#95a5a6'
    }
    return colors.get(risk_level, '#95a5a6')

def get_risk_icon(risk_level):
    """Get icon URL for risk level"""
    icons = {
        'High': 'https://img.icons8.com/fluency/96/high-risk.png',
        'Medium': 'https://img.icons8.com/fluency/96/medium-risk.png',
        'Low': 'https://img.icons8.com/fluency/96/ok.png',
        'Unknown': 'https://img.icons8.com/fluency/96/help.png'
    }
    return icons.get(risk_level, icons['Unknown'])