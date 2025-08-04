"""
Income Tax Optimizer - Flask Web Application
Focuses on the New Tax Regime (Section 115BAC) for FY 2024-25.
"""

from flask import Flask, render_template, request, jsonify, make_response, send_file
import utils
import json
from datetime import datetime
import io
# Replace WeasyPrint with ReportLab imports
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

app = Flask(__name__)

@app.route('/')
def index():
    """Render the main page with the tax calculator form"""
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    """Calculate tax and optimizations based on user inputs"""
    try:
        # Get form data
        data = request.form
        gross_salary = float(data.get('gross_salary', 0))
        current_nps_percent = float(data.get('current_nps_percent', 0))
        basic_da_percent = float(data.get('basic_da_percent', 50))  # Default to 50% if not provided
        
        # Perform tax optimization
        results = utils.optimize_nps(gross_salary, current_nps_percent, basic_da_percent)
        
        # Generate chart data
        chart_data = utils.generate_tax_chart_data(gross_salary, basic_da_percent)
        
        # Format currency values for display
        formatted_results = {
            "current": {
                "gross_salary": utils.format_currency(results["current"]["gross_salary"]),
                "standard_deduction": utils.format_currency(results["current"]["standard_deduction"]),
                "nps_deduction": utils.format_currency(results["current"]["nps_deduction"]),
                "taxable_income": utils.format_currency(results["current"]["taxable_income"]),
                "tax": utils.format_currency(results["current"]["tax"]),
                "nps_percent": results["current"]["nps_percent"],
                "tax_breakdown": [(label, utils.format_currency(amount)) for label, amount in results["current"]["tax_breakdown"]]
            },
            "optimized": {
                "gross_salary": utils.format_currency(results["optimized"]["gross_salary"]),
                "standard_deduction": utils.format_currency(results["optimized"]["standard_deduction"]),
                "nps_deduction": utils.format_currency(results["optimized"]["nps_deduction"]),
                "taxable_income": utils.format_currency(results["optimized"]["taxable_income"]),
                "tax": utils.format_currency(results["optimized"]["tax"]),
                "nps_percent": results["optimized"]["nps_percent"],
                "tax_breakdown": [(label, utils.format_currency(amount)) for label, amount in results["optimized"]["tax_breakdown"]]
            },
            "savings": utils.format_currency(results["savings"]),
            "recommended_nps_percent": results["recommended_nps_percent"],
            "max_possible_nps_percent": results["max_possible_nps_percent"],
            "effective_tax_rate_current": f"{(results['current']['tax'] / results['current']['gross_salary']) * 100:.2f}%",
            "effective_tax_rate_optimized": f"{(results['optimized']['tax'] / results['optimized']['gross_salary']) * 100:.2f}%"
        }
        
        # Add raw numbers for charts
        formatted_results["chart_data"] = chart_data
        
        # Store calculation results in session for PDF generation
        app.config['LAST_CALCULATION'] = {
            'results': formatted_results,
            'raw_results': results,
            'basic_da_percent': basic_da_percent
        }
        
        return jsonify({
            "success": True,
            "results": formatted_results
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        })

@app.route('/api/chart-data', methods=['POST'])
def get_chart_data():
    """API endpoint to get chart data for visualization"""
    try:
        data = request.json
        gross_salary = float(data.get('gross_salary', 0))
        basic_da_percent = float(data.get('basic_da_percent', 50))
        
        chart_data = utils.generate_tax_chart_data(gross_salary, basic_da_percent)
        
        return jsonify({
            "success": True,
            "chart_data": chart_data
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        })

@app.route('/generate-pdf', methods=['POST'])
def generate_pdf():
    """Generate a PDF report of the tax calculation using ReportLab"""
    try:
        # Get the latest calculation results
        calculation = app.config.get('LAST_CALCULATION')
        
        if not calculation:
            return jsonify({
                "success": False,
                "error": "No calculation data available. Please calculate tax first."
            })
        
        # Get the formatted results
        results = calculation['results']
        basic_da_percent = calculation['basic_da_percent']
        
        # Generate the current date for the report
        generated_date = datetime.now().strftime("%d %B %Y, %H:%M:%S")
        
        # Create a PDF using ReportLab
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=72)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Styles - Get sample stylesheet and create custom styles with unique names
        styles = getSampleStyleSheet()
        
        # Instead of adding with the same names, use existing or create with unique names
        title_style = styles["Title"]
        title_style.alignment = TA_CENTER
        
        subtitle_style = styles["Heading2"]
        subtitle_style.alignment = TA_CENTER
        subtitle_style.fontSize = 12
        
        heading_style = styles["Heading2"]
        
        normal_style = styles["Normal"]
        
        # Create custom styles with unique names
        savings_style = ParagraphStyle(name='SavingsStyle', 
                                       fontSize=12, 
                                       fontName='Helvetica-Bold',
                                       textColor=colors.green)
        
        # Add title
        elements.append(Paragraph('Income Tax Report', title_style))
        elements.append(Paragraph('New Tax Regime (Section 115BAC) - FY 2024-25', subtitle_style))
        elements.append(Paragraph(f'Generated on: {generated_date}', styles["Italic"]))
        elements.append(Spacer(1, 20))
        
        # Input Summary Section
        elements.append(Paragraph('Input Summary', heading_style))
        elements.append(Spacer(1, 10))
        
        # Input data
        input_data = [
            ['Parameter', 'Value'],
            ['Annual Gross Salary', results['current']['gross_salary']],
            ['Current Employer NPS Contribution', f"{results['current']['nps_percent']}%"],
            ['Basic + DA (% of Gross)', f"{basic_da_percent}%"]
        ]
        
        input_table = Table(input_data, colWidths=[200, 150])
        input_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(input_table)
        elements.append(Spacer(1, 20))
        
        # Recommendation Box
        elements.append(Paragraph('Tax Optimization Recommendation', heading_style))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(
            f"By increasing your employer NPS contribution to {results['recommended_nps_percent']}%, "
            f"you could save {results['savings']} in income tax.", savings_style))
        elements.append(Spacer(1, 20))
        
        # Current vs. Optimized Comparison
        elements.append(Paragraph('Current vs. Optimized Tax Comparison', heading_style))
        elements.append(Spacer(1, 10))
        
        comparison_data = [
            ['Parameter', 'Current', 'Optimized'],
            ['Gross Salary', results['current']['gross_salary'], results['optimized']['gross_salary']],
            ['Standard Deduction', results['current']['standard_deduction'], results['optimized']['standard_deduction']],
            ['NPS Contribution', results['current']['nps_deduction'], results['optimized']['nps_deduction']],
            ['Taxable Income', results['current']['taxable_income'], results['optimized']['taxable_income']],
            ['NPS Percentage', f"{results['current']['nps_percent']}%", f"{results['optimized']['nps_percent']}%"],
            ['Tax Payable', results['current']['tax'], results['optimized']['tax']],
            ['Effective Tax Rate', results['effective_tax_rate_current'], results['effective_tax_rate_optimized']]
        ]
        
        comp_table = Table(comparison_data, colWidths=[150, 100, 100])
        comp_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (1, 6), (2, 6), 'Helvetica-Bold'),  # Make tax payable bold
            ('TEXTCOLOR', (1, 6), (2, 6), colors.blue)  # Make tax payable blue
        ]))
        
        elements.append(comp_table)
        elements.append(Spacer(1, 20))
        
        # Current Tax Breakdown
        elements.append(Paragraph('Current Tax Breakdown', heading_style))
        elements.append(Spacer(1, 10))
        
        current_breakdown_data = [['Slab / Component', 'Amount']]
        for item in results['current']['tax_breakdown']:
            current_breakdown_data.append([item[0], item[1]])
        
        current_breakdown_data.append(['Total Tax', results['current']['tax']])
        
        current_breakdown_table = Table(current_breakdown_data, colWidths=[250, 100])
        current_breakdown_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),  # Make total row bold
            ('TEXTCOLOR', (1, -1), (1, -1), colors.blue)  # Make total amount blue
        ]))
        
        elements.append(current_breakdown_table)
        elements.append(Spacer(1, 20))
        
        # Optimized Tax Breakdown
        elements.append(Paragraph('Optimized Tax Breakdown', heading_style))
        elements.append(Spacer(1, 10))
        
        optimized_breakdown_data = [['Slab / Component', 'Amount']]
        for item in results['optimized']['tax_breakdown']:
            optimized_breakdown_data.append([item[0], item[1]])
        
        optimized_breakdown_data.append(['Total Tax', results['optimized']['tax']])
        
        optimized_breakdown_table = Table(optimized_breakdown_data, colWidths=[250, 100])
        optimized_breakdown_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),  # Make total row bold
            ('TEXTCOLOR', (1, -1), (1, -1), colors.blue)  # Make total amount blue
        ]))
        
        elements.append(optimized_breakdown_table)
        elements.append(Spacer(1, 20))
        
        # Notes section
        elements.append(Paragraph('Notes & Assumptions', heading_style))
        elements.append(Spacer(1, 10))
        
        notes = [
            "Tax calculations are based on New Tax Regime (Section 115BAC) for FY 2024-25.",
            "Standard deduction of ₹50,000 is automatically applied.",
            "Only employer NPS contributions (Section 80CCD(2)) are considered for optimization, as they are allowed in the New Regime.",
            "NPS contribution is capped at 10% of Basic + DA and ₹2,00,000 per year.",
            "Health and Education Cess of 4% is applied on the calculated tax.",
            "Tax rebate under Section 87A (up to ₹25,000) is applied for income up to ₹7,00,000.",
            "Marginal relief for income slightly above ₹7,00,000 is also considered.",
            "This calculator is for educational purposes only. Please consult a tax professional for personalized advice."
        ]
        
        for note in notes:
            elements.append(Paragraph(f"• {note}", normal_style))
            elements.append(Spacer(1, 5))
        
        elements.append(Spacer(1, 20))
        
        # Footer
        elements.append(Paragraph('This report is for educational purposes only. Please consult a tax professional for personalized advice.', styles["Italic"]))
        elements.append(Paragraph('Income Tax Optimizer App © 2024 | New Tax Regime Calculator', styles["Italic"]))
        
        # Build PDF
        doc.build(elements)
        
        # Get the value of the BytesIO buffer and write it to the response
        pdf_data = buffer.getvalue()
        buffer.close()
        
        # Create response
        response = make_response(pdf_data)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'attachment; filename=tax_report.pdf'
        
        return response
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to generate PDF: {str(e)}"
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000) 