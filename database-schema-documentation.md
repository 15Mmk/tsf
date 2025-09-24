# WSU Student Registration Database Schema Documentation

## Student Database Schema

The student database contains comprehensive information about each student, including:

### Personal Information
- Student ID
- Full name
- Contact details (phone, email)
- ID number
- Date of birth
- Address

### Academic Information
- Program enrolled
- Current year of study
- Enrolled modules
- Academic status
- GPA

### Financial Information
- Outstanding balance
- Payment history
- Bursary eligibility
- Payment plan details

### Residence Information
- Residence status
- Residence name (if applicable)
- Room number (if applicable)

## Module Database Schema

The module database contains information about all available modules:

### Module Details
- Module code
- Module name
- Faculty and department
- Credit value
- Level
- Semester offered

### Prerequisites and Requirements
- Prerequisite modules
- Learning outcomes
- Assessment methods

### Scheduling Information
- Lecture times and venues
- Practical/tutorial sessions
- Capacity and enrollment numbers

### Staff Information
- Lecturers
- Contact details
- Office locations

## Integration with n8n Workflow

The database schemas are integrated with the n8n workflow through:

1. **File Reading Nodes**: The workflow reads the JSON files containing student and module data
2. **Data Processing**: The workflow processes and filters the data as needed
3. **Dynamic Responses**: WhatsApp messages include personalized information from the databases
4. **Conditional Logic**: The workflow uses student and module data to determine appropriate responses

This integration enables the WhatsApp agent to provide personalized, accurate information to students based on their specific academic situation and available modules.