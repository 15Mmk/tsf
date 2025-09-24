# WhatsApp-based Intelligent Agent for Student Registration

This project implements an n8n workflow for a WhatsApp-based Intelligent Agent designed to streamline student registration processes at WSU.

## Features

- **Proactive Notifications**: Automatically inform students about registration timelines, bursary opportunities, and residence availability
- **Conversational Guidance**: Interactive, step-by-step support for academic and residence registration using NLP
- **Secure Payments & Verification**: Integration with trusted payment gateways
- **Smart Document Delivery**: Generate and share proof of registration, fee statements, and timetables in PDF format
- **Calendar & Timetable Sync**: Integration with Outlook/Google calendars
- **Data Security & Compliance**: Encrypted student data storage

## Setup Instructions

1. Install n8n: `npm install n8n -g`
2. Import the workflow JSON file into your n8n instance
3. Configure the WhatsApp Business API credentials
4. Set up the required database connections
5. Activate the workflow

## Workflow Components

The workflow consists of multiple interconnected components that handle different aspects of the student registration process.

## Requirements

- n8n (latest version)
- WhatsApp Business API account
- Database for student information
- PDF generation service
- Calendar API integration