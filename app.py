from flask import Flask, render_template, request, jsonify, session
import json
import os
import re
import random
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = 'wsu_student_registration_secret_key'

# Load enhanced mock data
def load_data():
    try:
        with open('enhanced-mock-data.json', 'r') as file:
            data = json.load(file)
            return data, data  # Return the same data twice to maintain compatibility
    except FileNotFoundError:
        # Fallback to original data sources if enhanced data not found
        try:
            with open('student-database-schema.json', 'r') as f:
                student_data = json.load(f)
            
            with open('module-database-schema.json', 'r') as f:
                module_data = json.load(f)
            
            return student_data, module_data
        except:
            # Return empty data if no files are found
            return {"students": []}, {"modules": []}

# Smart message processing
def process_message(message, student_id=None):
    # Simple NLP-like intent detection
    intents = {
        'registration': ['register', 'registration', 'enroll', 'sign up', 'modules', 'courses'],
        'bursary': ['bursary', 'financial aid', 'scholarship', 'funding', 'nsfas', 'money', 'finance'],
        'residence': ['residence', 'accommodation', 'housing', 'dorm', 'stay', 'live'],
        'document': ['document', 'transcript', 'certificate', 'proof', 'statement', 'timetable'],
        'calendar': ['calendar', 'schedule', 'timetable', 'dates', 'events', 'sync'],
        'payment': ['payment', 'pay', 'fee', 'fees', 'invoice', 'bill', 'money'],
        'greeting': ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening'],
        'help': ['help', 'assist', 'support', 'guide', 'info', 'information'],
        'auth': ['login', 'signin', 'log in', 'sign in', 'authenticate', 'verify', 'student number']
    }
    
    # Check for student ID format (e.g., S12345678)
    student_id_match = re.search(r'[sS]\d{8}', message)
    if student_id_match:
        return 'auth', student_id_match.group(0)
    
    # Check for numeric selection
    if message.isdigit() and 1 <= int(message) <= 5:
        return ['registration', 'bursary', 'residence', 'document', 'calendar'][int(message)-1], None
    
    # Check for intents
    message_lower = message.lower()
    for intent, keywords in intents.items():
        for keyword in keywords:
            if keyword in message_lower:
                return intent, None
    
    # If no intent is detected, try to understand context
    if any(word in message_lower for word in ['yes', 'yeah', 'sure', 'ok', 'okay']):
        return 'affirmative', None
    if any(word in message_lower for word in ['no', 'nope', 'not', "don't", 'dont']):
        return 'negative', None
    
    return 'unknown', None

# Get student by ID
def get_student(student_id):
    student_data, _ = load_data()
    for student in student_data['students']:
        # Support both data structures (original and enhanced)
        student_id_field = student.get('studentID', student.get('id', ''))
        if student_id_field.lower() == student_id.lower():
            return student
    return None

# Routes
@app.route('/')
def index():
    # Initialize session if not already done
    if 'conversation_id' not in session:
        session['conversation_id'] = str(uuid.uuid4())
        session['authenticated'] = False
        session['student_id'] = None
        session['context'] = 'greeting'
        session['last_intent'] = None
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    student_data, module_data = load_data()
    message = request.json.get('message', '').strip()
    
    # Process the message to determine intent
    intent, extracted_id = process_message(message)
    
    # Update session context
    if intent != 'unknown':
        session['last_intent'] = intent
    
    # Handle authentication
    if intent == 'auth' or extracted_id:
        student_id = extracted_id or message
        student = get_student(student_id)
        if student:
            session['authenticated'] = True
            session['student_id'] = student_id
            # Support both data structures (original and enhanced)
            first_name = student.get('personal', {}).get('firstName', student.get('firstName', 'Student'))
            session['student_name'] = first_name
            return jsonify({
                "text": f"Welcome, {first_name}! You've been authenticated successfully. How can I help you today?\n\n1. Registration Information\n2. Bursary Applications\n3. Residence Applications\n4. Request Documents\n5. Calendar Integration\n\nReply with a number or type your query."
            })
        else:
            return jsonify({
                "text": "I couldn't find a student with that ID. Please try again or type 'help' for assistance."
            })
    
    # Get current student if authenticated
    current_student = None
    if session.get('authenticated') and session.get('student_id'):
        current_student = get_student(session['student_id'])
    
    # Default to first student if not authenticated (for demo purposes)
    if not current_student and student_data.get('students') and len(student_data['students']) > 0:
        current_student = student_data['students'][0]
    
    # Handle greeting
    if intent == 'greeting':
        greeting_responses = [
            "Hello! How can I assist you with your student registration today?",
            "Hi there! Welcome to the WSU Student Registration Assistant.",
            "Greetings! I'm here to help with your registration needs."
        ]
        return jsonify({
            "text": f"{random.choice(greeting_responses)}\n\n1. Registration Information\n2. Bursary Applications\n3. Residence Applications\n4. Request Documents\n5. Calendar Integration\n\nReply with a number or type your query."
        })
    
    # Handle help
    if intent == 'help':
        return jsonify({
            "text": "I can help you with the following:\n\n1. Registration Information - Check course availability and register for classes\n2. Bursary Applications - Apply for financial aid and check eligibility\n3. Residence Applications - Apply for campus housing\n4. Request Documents - Get transcripts, proof of registration, etc.\n5. Calendar Integration - Sync your academic calendar\n\nYou can type a number or use keywords like 'bursary' or 'residence'."
        })
    
    # Handle registration intent
    if intent == 'registration':
        # Get personalized module recommendations based on student's program
        student_program = current_student.get('academic', {}).get('program', 'General')
        recommended_modules = []
        
        # Support both data structures
        for module in module_data.get('modules', []):
            module_code = module.get('moduleCode', module.get('code', ''))
            module_name = module.get('moduleName', module.get('name', ''))
            faculty = module.get('faculty', '')
            
            # Try to match modules to student program
            if faculty and faculty in student_program:
                recommended_modules.append({'moduleCode': module_code, 'moduleName': module_name})
            elif not faculty and len(recommended_modules) < 3:
                # For enhanced data that might not have faculty field
                recommended_modules.append({'moduleCode': module_code, 'moduleName': module_name})
        
        # If no matches, just use the first few modules
        if not recommended_modules and module_data.get('modules'):
            for module in module_data['modules'][:3]:
                module_code = module.get('moduleCode', module.get('code', ''))
                module_name = module.get('moduleName', module.get('name', ''))
                recommended_modules.append({'moduleCode': module_code, 'moduleName': module_name})
        
        # Limit to 3 recommendations
        recommended_modules = recommended_modules[:3]
        modules_list = ", ".join([f"{m['moduleCode']}: {m['moduleName']}" for m in recommended_modules])
        
        # Check if student is eligible based on academic standing
        academic_standing = current_student.get('academic', {}).get('academicStanding', 'Good Standing')
        eligibility_message = ""
        
        if academic_standing == "Good Standing":
            eligibility_message = "You are in good academic standing and eligible to register for all courses."
        elif academic_standing == "Academic Probation":
            eligibility_message = "You are on academic probation. You may register but are limited to 3 courses per semester."
        else:
            eligibility_message = "Please consult with an academic advisor before registration."
        
        return jsonify({
            "text": f"Here's your personalized registration information:\n\n- Registration for the new semester is open from January 15 to February 28\n- Recommended modules for your program ({student_program}): {modules_list}\n- {eligibility_message}\n- Required documents: ID, proof of residence, previous academic records\n\nWould you like to:\n1. Start registration process\n2. Check eligibility\n3. View registration fees"
        })
    
    # Handle bursary intent
    elif intent == 'bursary':
        is_eligible = current_student['financial']['bursaryEligible']
        household_income = current_student['financial'].get('householdIncome', 'Not provided')
        academic_average = current_student['academic'].get('averageGrade', 'Not available')
        
        # Personalized bursary recommendations
        recommended_bursaries = []
        if is_eligible:
            if household_income and int(household_income.replace('R', '').replace(',', '')) < 350000:
                recommended_bursaries.append("NSFAS")
            if academic_average and int(academic_average.replace('%', '')) > 70:
                recommended_bursaries.append("WSU Merit Bursary")
            recommended_bursaries.append("Corporate Bursaries")
        
        bursary_list = ", ".join(recommended_bursaries) if recommended_bursaries else "None currently recommended"
        eligibility_text = 'You appear to be eligible based on your profile' if is_eligible else 'Based on your current profile, you may not be eligible for all bursaries'
        
        return jsonify({
            "text": f"Here's your personalized bursary information:\n\n- Recommended bursaries: {bursary_list}\n- Application deadlines: March 31, 2024\n- Eligibility status: {eligibility_text}\n- Your academic average: {academic_average}\n- Your household income: {household_income}\n- Required documents: ID, household income proof, academic records\n\nWould you like to:\n1. Check eligibility criteria\n2. Start application process\n3. Track existing application"
        })
    
    # Handle residence intent
    elif intent == 'residence':
        residence_status = current_student['residence']['status']
        current_residence = current_student['residence'].get('residenceName', 'Not assigned')
        room_type = current_student['residence'].get('roomType', 'Not assigned')
        
        # Personalized residence recommendations based on gender and year of study
        gender = current_student['personal']['gender']
        year_of_study = current_student['academic']['yearOfStudy']
        
        recommended_residences = []
        if gender.lower() == 'male':
            recommended_residences.append("Nelson Mandela Hall")
            if int(year_of_study) > 2:
                recommended_residences.append("OR Tambo Hall")
        else:
            recommended_residences.append("Winnie Madikizela Hall")
            if int(year_of_study) > 2:
                recommended_residences.append("Lillian Ngoyi Hall")
        
        residence_list = ", ".join(recommended_residences)
        
        status_message = ""
        if residence_status == "Assigned":
            status_message = f"You are currently assigned to {current_residence} ({room_type})."
        elif residence_status == "Pending":
            status_message = "Your residence application is pending approval."
        elif residence_status == "Not Applied":
            status_message = "You have not applied for residence yet."
        
        return jsonify({
            "text": f"Here's your personalized residence information:\n\n- Recommended residences for you: {residence_list}\n- Application deadline: February 15, 2024\n- Current status: {status_message}\n\nWould you like to:\n1. Check availability\n2. Start application process\n3. View residence facilities"
        })
    
    # Handle document intent
    elif intent == 'document':
        balance = current_student['financial']['outstandingBalance']
        enrolled_modules = current_student['academic']['enrolledModules']
        module_count = len(enrolled_modules)
        module_codes = ", ".join([m['moduleCode'] for m in enrolled_modules])
        
        # Check if there are restrictions based on financial standing
        financial_restriction = ""
        if int(balance.replace('R', '').replace(',', '')) > 5000:
            financial_restriction = "\n\nNOTE: Due to your outstanding balance, some document requests may require financial clearance."
        
        return jsonify({
            "text": f"Here are the documents you can request:\n\n1. Proof of Registration\n2. Fee Statement (Current balance: {balance})\n3. Academic Transcript ({module_count} modules)\n4. Timetable for {module_codes}{financial_restriction}\n\nReply with the number of the document you need."
        })
    
    # Handle calendar intent
    elif intent == 'calendar':
        # Get upcoming events based on student's enrolled modules
        enrolled_modules = current_student['academic']['enrolledModules']
        
        # Create mock calendar events
        today = datetime.now()
        month = today.month
        year = today.year
        
        events = []
        for i, module in enumerate(enrolled_modules):
            events.append(f"{module['moduleCode']} Lecture: {year}-{month:02d}-{(i+10):02d} 10:00")
            events.append(f"{module['moduleCode']} Tutorial: {year}-{month:02d}-{(i+12):02d} 14:00")
        
        events_text = "\n".join(events[:5])  # Limit to 5 events
        
        return jsonify({
            "text": f"I can sync your academic calendar with:\n\n1. Google Calendar\n2. Outlook Calendar\n3. Apple Calendar\n\nUpcoming events to sync:\n{events_text}\n\nWhich calendar would you like to use?"
        })
    
    # Handle payment intent
    elif intent == 'payment':
        balance = current_student['financial']['outstandingBalance']
        balance_value = int(balance.replace('R', '').replace(',', ''))
        
        # Calculate payment breakdown
        registration_fee = 1500
        tuition_remaining = max(0, balance_value - registration_fee)
        residence_fee = 25000 if current_student['residence']['status'] == "Assigned" else 0
        
        payment_options = [
            f"1. Registration Fee: R{registration_fee}",
            f"2. Tuition Fee: R{tuition_remaining}" if tuition_remaining > 0 else "2. Tuition Fee: Paid"
        ]
        
        if residence_fee > 0:
            payment_options.append(f"3. Residence Fee: R{residence_fee}")
        
        payment_text = "\n".join(payment_options)
        
        return jsonify({
            "text": f"Here are your payment options (Total outstanding: {balance}):\n\n{payment_text}\n\nWhich payment would you like to make? You can also type 'payment plan' to see installment options."
        })
    
    # Handle unknown intent
    elif intent == 'unknown':
        suggestions = [
            "I'm not sure I understand. Try asking about registration, bursaries, residence, documents, or calendar.",
            "Could you rephrase that? You can type a number (1-5) or use keywords like 'registration' or 'bursary'.",
            "I didn't catch that. Try asking for 'help' to see what I can assist with."
        ]
        return jsonify({
            "text": random.choice(suggestions)
        })
    
    # Default welcome message
    return jsonify({
        "text": "Welcome to WSU Student Registration Assistant! How can I help you today?\n\n1. Registration Information\n2. Bursary Applications\n3. Residence Applications\n4. Request Documents\n5. Calendar Integration\n\nReply with a number or type your query."
    })

if __name__ == '__main__':
    app.run(debug=True)