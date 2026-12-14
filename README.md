# REPP – Real Estate Price Prediction System

A Django-based web application that predicts real estate property prices using Machine Learning.

## About the Project

REPP (Real Estate Price Prediction System) helps users estimate property prices based on property details such as location, area, number of bedrooms, and bathrooms.

The application uses a Linear Regression model to generate estimated property prices.

## Features

- User Registration and Login
- Real Estate Price Prediction
- Machine Learning-based Price Estimation
- Save and View Previous Predictions
- Property Cost Comparison
- Property Analysis
- PDF Report Generation
- User Profile Management
- Contact Page
- Django Admin Panel

## Technologies Used

- Python
- Django
- Machine Learning
- Scikit-learn
- NumPy
- SQLite
- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Joblib
- ReportLab

## Machine Learning

The project uses Linear Regression to estimate property prices based on property-related input features.

## Project Structure

```text
REPP/
│
├── REPP/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── price_prediction/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── train_model.py
│   └── price_model.pkl
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/sandipdas1833-rgb/REPP-Real-Estate-Price-Prediction.git
```

2. Navigate to the project folder:

```bash
cd REPP-Real-Estate-Price-Prediction
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the virtual environment:

```bash
venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Apply migrations:

```bash
python manage.py migrate
```

7. Start the development server:

```bash
python manage.py runserver
```

8. Open in your browser:

```text
http://127.0.0.1:8000/
```

## Developer

**Sandip Kumar Das**

B.Tech – Computer Science and Engineering

GitHub: https://github.com/sandipdas1833-rgb