import re

EMERGENCY_KEYWORDS = ["chest pain", "breathing problem", "emergency", "severe pain", "heart attack", "stroke"]

# Mock doctor database
DOCTORS = {
    "cardiology": {"name": "Dr. John", "floor": 2, "room": 205, "times": ["10:00 AM", "11:30 AM", "02:00 PM"]},
    "neurology": {"name": "Dr. Smith", "floor": 3, "room": 310, "times": ["09:00 AM", "01:00 PM"]},
    "orthopedics": {"name": "Dr. Davis", "floor": 1, "room": 105, "times": ["10:30 AM", "03:00 PM"]},
    "general": {"name": "Dr. Wilson", "floor": 1, "room": 112, "times": ["09:30 AM", "11:00 AM", "04:00 PM"]}
}

def analyze_message(message, state=None):
    """
    A simple state machine chatbot for hospital reception.
    state: dict to store current conversation context
    Returns: (response_message, updated_state, is_emergency)
    """
    if state is None:
        state = {"step": "initial"}

    msg_lower = message.lower()

    # 1. Check for emergency keywords
    for keyword in EMERGENCY_KEYWORDS:
        if keyword in msg_lower:
            return "EMERGENCY DETECTED. Redirecting to Emergency Evaluation...", state, True

    # State Machine Handling
    if state["step"] == "initial":
        if "appointment" in msg_lower or "doctor" in msg_lower or "see" in msg_lower:
            state["step"] = "collect_name"
            return "I can help you book an appointment. Could you please provide your full name?", state, False
        if "department" in msg_lower or "info" in msg_lower:
            return "We have Cardiology, Neurology, Orthopedics, and General departments. Would you like to book an appointment?", state, False
        
        return "Hello! I am the MedAssist Virtual Receptionist. I can help you book doctor appointments, get department info, or answer hospital-related questions. How can I help you today?", state, False

    elif state["step"] == "collect_name":
        state["patient_name"] = message
        state["step"] = "collect_age"
        return f"Nice to meet you, {message}. What is your age?", state, False

    elif state["step"] == "collect_age":
        state["age"] = message
        state["step"] = "collect_symptoms"
        return "Could you briefly describe your symptoms or the department you wish to visit (e.g., Cardiology, General)?", state, False

    elif state["step"] == "collect_symptoms":
        state["symptoms"] = message
        
        # Determine department based on symptoms broadly
        department = "general"
        if "heart" in msg_lower or "cardio" in msg_lower or "pain" in msg_lower:
            department = "cardiology"
        elif "brain" in msg_lower or "neuro" in msg_lower or "headache" in msg_lower:
            department = "neurology"
        elif "bone" in msg_lower or "joint" in msg_lower or "ortho" in msg_lower:
            department = "orthopedics"
        
        state["department"] = department
        state["step"] = "collect_date"
        return f"Based on your symptoms, I recommend the {department.title()} department. What is your preferred date for the appointment? (e.g., Today, Tomorrow, YYYY-MM-DD)", state, False

    elif state["step"] == "collect_date":
        state["date"] = message
        department = state["department"]
        doc = DOCTORS.get(department, DOCTORS["general"])
        time_slot = doc["times"][0] # Pick abstract first available
        
        response = (
            f"Appointment Confirmed!<br>"
            f"Patient: {state.get('patient_name')}<br>"
            f"Doctor Name: {doc['name']}<br>"
            f"Department: {department.title()}<br>"
            f"Available Time Slot: {time_slot} ({state['date']})<br>"
            f"Floor Number: {doc['floor']}<br>"
            f"Room Number: {doc['room']}<br><br>"
            f"Is there anything else I can assist you with?"
        )
        
        state["step"] = "initial" # Reset state for new questions
        return response, state, False

    return "I'm sorry, I didn't quite catch that. You can ask me to book an appointment or get department info.", state, False
