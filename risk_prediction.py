def predict_risk(heart_rate, systolic_bp, diastolic_bp, severity_level, symptoms):
    """
    Evaluates patient risk level based on simple rule-based logic.
    
    Rule 1: If heart rate > 180 bpm AND systolic BP > 180 -> Critical
    Rule 2: If heart rate between 120 and 180 OR systolic BP between 150 and 180 -> High
    Rule 3: If heart rate < 120 AND systolic BP < 140 -> Moderate
    """
    try:
        hr = float(heart_rate)
        sys_bp = float(systolic_bp)
    except ValueError:
        return "Unknown"

    if hr > 180 and sys_bp > 180:
        return "Critical"
    elif (120 <= hr <= 180) or (150 <= sys_bp <= 180):
        return "High"
    elif hr < 120 and sys_bp < 140:
        return "Moderate"
    
    # Fallback based on severity level
    if severity_level.lower() == 'high':
        return "High"
    elif severity_level.lower() == 'medium':
        return "Moderate"
    else:
        return "Low"

def allocate_room(risk_level, resources):
    """
    Allocates room based on risk level and available resources.
    Returns (allocated_room, bed_number, wheelchair_status, alert, updated_resources)
    """
    allocated = "Waiting Area"
    bed_num = "N/A"
    wheelchair_status = "Not Required"
    alert = None

    if risk_level == "Critical":
        if resources['icu_beds'] > 0:
            allocated = "ICU Room"
            bed_num = f"ICU-{resources['icu_beds']}"
            resources['icu_beds'] -= 1
        else:
            alert = "Surge Alert: ICU beds are full. Additional resources required."
            
    elif risk_level == "High":
        if resources['emergency_rooms'] > 0:
            allocated = "Emergency Room"
            bed_num = f"ER-{resources['emergency_rooms']}"
            resources['emergency_rooms'] -= 1
        else:
            alert = "Surge Alert: Emergency rooms are full. Additional resources required."
            
    elif risk_level in ["Moderate", "Low"]:
        if resources['normal_beds'] > 0:
            allocated = "Normal Ward"
            bed_num = f"W-{resources['normal_beds']}"
            resources['normal_beds'] -= 1
        else:
            alert = "Surge Alert: Normal beds are full. Additional resources required."

    if resources['wheelchairs'] > 0:
        wheelchair_status = "Available (Assigned)"
        resources['wheelchairs'] -= 1
    else:
        wheelchair_status = "Unavailable"
        if not alert: # prioritize room alerts
            alert = "Surge Alert: Wheelchairs are full. Additional resources required."

    return allocated, bed_num, wheelchair_status, alert, resources
