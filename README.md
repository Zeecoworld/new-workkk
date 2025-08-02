# DIGITAL TRAINING ACADEMY Project Platform (API)

## Overview
The Digital Training Academy Project API is the backend component of a Nigerian government-backed initiative designed to empower citizens, particularly youth, women, and underserved groups, with in-demand digital and professional skills. Built in partnership with Coursera, this API facilitates seamless integration with Coursera’s platform, enabling learner registration, course access, progress tracking, and real-time analytics for stakeholders.

## Project Objectives
- **Accessibility**: Deliver high-quality digital learning to millions of Nigerian citizens.
- **Skills Gap**: Enhance employability and entrepreneurship by bridging the skills gap.
- **Integration**: Seamlessly integrate with Coursera’s platform for course access via APIs.
- **Tracking & Analytics**: Monitor learner progress, completion rates, and program impact through dashboards and exportable reports.
- **Stakeholder Insights**: Provide real-time data and KPIs (enrollment, completion, dropout, feedback) for policymakers and donors.

## Features
- **API Endpoints**: Support for user registration, profile capture, and NIN verification.
- **Course Integration**: Seamless access to Coursera courses via APIs or partner tools.
- **Admin Dashboard Support**:
  - Cohort management and course assignment.
  - Real-time progress tracking (registrations, active users, completions, dropouts).
  - Visualization of KPIs (e.g., completion rates, job placement outcomes, session analytics).
  - Role-based access for learners, administrators, and government officials.
- **Mentee Support**: One-on-one chat functionality for mentees.
- **Notifications**: Email and SMS notifications for users.
- **Analytics**: Exportable reports for ministries and donors, including data by qualification, state, and location.

## Technology Stack
- **Framework**: Django (Django REST Framework) for robust backend development and API management.
- **Media Storage**: AWS S3 for secure and scalable storage of media files.
- **Email Service**: SendGrid for reliable email notifications and communication.
- **NIN Verification**: Dojah for secure National Identification Number verification.
- **SMS Service**: Termii for SMS notifications and user engagement.

## Functional Requirements
### General Public/Learners
- Register and create profiles with NIN verification.
- Access curated Coursera learning tracks.
- Receive notifications via email (SendGrid) and SMS (Termii).
- Engage in one-on-one chats with mentors.

### Administrators
- Manage cohorts and assign courses by region, cohort, or demographic.
- Monitor real-time data on learner engagement, completion rates, and dropouts.
- Generate and export analytics reports for stakeholders.
- View dashboards with KPIs, including:
  - Total registrations, active users, and completions.
  - Number of Coursera-generated certificates.
  - Session timing and data usage.
  - Job placement outcomes and employment status.

## Installation
1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Prunedge-Dev-Team/coursera_api.git
   cd coursera_api
   ```

2. **Set Up Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   Copy the `.env.example` file to `.env` in the project root and update the values:
   ```bash
   cp .env.example .env
   ```

5. **Run Migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Start the Development Server**:
   ```bash
   python manage.py runserver
   ```

## Usage
- **API Access**: The API provides endpoints for learner registration, NIN verification via Dojah, and course access through Coursera integration.
- **Admin Access**: Use the admin interface to manage cohorts, assign courses, and access analytics.
- **Notifications**: Configure SendGrid and Termii for email and SMS notifications.
- **Analytics**: Generate and export reports via API endpoints for stakeholder insights.

## Contributing
Contributions to the API are welcome! Please follow these steps:
1. Fork the repository.
2. Create a new branch (`git checkout -b feature/your-feature`).
3. Commit your changes (`git commit -m "Add your feature"`).
4. Push to the branch (`git push origin feature/your-feature`).
5. Open a pull request.

## Contact
For inquiries, contact the project team at [info@prunedge.com](mailto:info@prunedge.com) or visit [www.prunedge.com](http://www.prunedge.com).
