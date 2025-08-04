# Income Tax Optimizer

A Flask-based web application for optimizing income tax under India's New Tax Regime (Section 115BAC) for FY 2024-25.

## Features

- Calculate tax under the New Tax Regime
- Provide personalized tax-saving suggestions through employer NPS contribution optimization
- Display clear before-vs-after tax comparisons
- Visualize tax impacts with interactive charts
- Run entirely on localhost without internet dependency

## Tax Features Included

- New Regime tax slabs with 4% health & education cess
- Automatic ₹50,000 standard deduction
- Section 87A rebate (up to ₹7L)
- Marginal relief for income slightly above ₹7L
- NPS optimization up to 10% of Basic + DA (₹2L max)

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. Clone this repository or download the source code:
   ```
   git clone <repository-url>
   ```

2. Navigate to the project directory:
   ```
   cd Tax_app
   ```

3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

### Running the Application

1. Start the Flask development server:
   ```
   python app.py
   ```

2. Open your web browser and visit:
   ```
   http://127.0.0.1:5000/
   ```

## Usage

1. Enter your annual gross salary
2. Input your current employer NPS contribution percentage
3. Specify your Basic + DA as a percentage of gross salary (typically 40-60%)
4. Click "Calculate Tax & Optimize"
5. View your tax breakdown and optimization recommendations

## Project Structure

```
income-tax-optimizer/
│
├── app.py                   # Flask application
├── utils.py                 # Tax calculation logic
├── requirements.txt         # Python dependencies
│
├── templates/
│   └── index.html           # HTML template
│
└── static/
    ├── css/
    │   └── style.css        # CSS styles
    └── js/
        └── charts.js        # JavaScript for charts and UI
```

## Note

This application is for educational purposes only. Always consult with a qualified tax professional for personalized tax advice. 