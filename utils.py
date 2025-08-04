"""
Tax calculation utilities for the Income Tax Optimizer app.
Focuses on the New Tax Regime (Section 115BAC) for FY 2024-25.
"""

def calculate_standard_deduction(gross_salary):
    """Apply standard deduction of ₹50,000 under New Tax Regime"""
    return min(50000, gross_salary)

def calculate_employer_nps_deduction(gross_salary, basic_da_percent, nps_contribution_percent):
    """
    Calculate employer NPS contribution deduction under Section 80CCD(2)
    
    Args:
        gross_salary: Annual gross salary
        basic_da_percent: Basic + DA as percentage of gross salary (typically 40-60%)
        nps_contribution_percent: Employer's NPS contribution as percentage of Basic + DA
        
    Returns:
        Eligible NPS deduction amount
    """
    basic_da = gross_salary * (basic_da_percent / 100)
    max_nps_contribution = min(basic_da * (nps_contribution_percent / 100), 200000)
    return max_nps_contribution

def calculate_tax_new_regime(taxable_income):
    """
    Calculate tax under New Regime for FY 2024-25
    
    Args:
        taxable_income: Taxable income after all applicable deductions
        
    Returns:
        Tuple of (tax_amount, tax_breakdown)
    """
    # Tax slabs for New Regime FY 2024-25
    tax = 0
    tax_breakdown = []
    
    # Up to ₹3,00,000 - Nil
    if taxable_income <= 300000:
        return 0, [("Up to ₹3,00,000", 0)]
    else:
        tax_breakdown.append(("Up to ₹3,00,000", 0))
    
    # ₹3,00,001 to ₹6,00,000 - 5%
    if taxable_income <= 600000:
        slab_tax = (taxable_income - 300000) * 0.05
        tax += slab_tax
        tax_breakdown.append(("₹3,00,001 to ₹6,00,000 (5%)", slab_tax))
    else:
        slab_tax = (600000 - 300000) * 0.05
        tax += slab_tax
        tax_breakdown.append(("₹3,00,001 to ₹6,00,000 (5%)", slab_tax))
    
    # ₹6,00,001 to ₹9,00,000 - 10%
    if taxable_income <= 900000:
        slab_tax = (taxable_income - 600000) * 0.1
        tax += slab_tax
        tax_breakdown.append(("₹6,00,001 to ₹9,00,000 (10%)", slab_tax))
    else:
        slab_tax = (900000 - 600000) * 0.1
        tax += slab_tax
        tax_breakdown.append(("₹6,00,001 to ₹9,00,000 (10%)", slab_tax))
    
    # ₹9,00,001 to ₹12,00,000 - 15%
    if taxable_income <= 1200000:
        slab_tax = (taxable_income - 900000) * 0.15
        tax += slab_tax
        tax_breakdown.append(("₹9,00,001 to ₹12,00,000 (15%)", slab_tax))
    else:
        slab_tax = (1200000 - 900000) * 0.15
        tax += slab_tax
        tax_breakdown.append(("₹9,00,001 to ₹12,00,000 (15%)", slab_tax))
    
    # ₹12,00,001 to ₹15,00,000 - 20%
    if taxable_income <= 1500000:
        slab_tax = (taxable_income - 1200000) * 0.2
        tax += slab_tax
        tax_breakdown.append(("₹12,00,001 to ₹15,00,000 (20%)", slab_tax))
    else:
        slab_tax = (1500000 - 1200000) * 0.2
        tax += slab_tax
        tax_breakdown.append(("₹12,00,001 to ₹15,00,000 (20%)", slab_tax))
    
    # Above ₹15,00,000 - 30%
    if taxable_income > 1500000:
        slab_tax = (taxable_income - 1500000) * 0.3
        tax += slab_tax
        tax_breakdown.append(("Above ₹15,00,000 (30%)", slab_tax))
    
    # Apply rebate under Section 87A
    if taxable_income <= 700000:
        rebate = min(tax, 25000)
        tax -= rebate
        tax_breakdown.append(("Rebate u/s 87A", -rebate))
    
    # Apply 4% health & education cess
    cess = tax * 0.04
    tax += cess
    tax_breakdown.append(("Health & Education Cess (4%)", cess))
    
    return tax, tax_breakdown

def calculate_marginal_relief(taxable_income, tax_payable):
    """
    Calculate marginal relief for income slightly above ₹7,00,000
    
    Args:
        taxable_income: Taxable income after all applicable deductions
        tax_payable: Tax calculated before marginal relief
        
    Returns:
        Marginal relief amount
    """
    if taxable_income > 700000 and taxable_income <= 750000:
        additional_income = taxable_income - 700000
        tax_without_relief = tax_payable
        
        # Relief formula: Tax should not exceed 30% of income exceeding 7 lakh
        relief_limit = additional_income * 0.3
        
        if tax_without_relief > relief_limit:
            return tax_without_relief - relief_limit
    return 0

def optimize_nps(gross_salary, current_nps_percent, basic_da_percent=50):
    """
    Optimize employer NPS contribution to minimize tax liability
    
    Args:
        gross_salary: Annual gross salary
        current_nps_percent: Current employer NPS contribution (% of Basic+DA)
        basic_da_percent: Basic + DA as percentage of gross salary
        
    Returns:
        Dictionary with optimization details
    """
    results = {
        "current": {},
        "optimized": {},
        "savings": 0,
        "recommended_nps_percent": current_nps_percent,
        "max_possible_nps_percent": 10,
    }
    
    # Calculate current tax
    standard_deduction = calculate_standard_deduction(gross_salary)
    current_nps_deduction = calculate_employer_nps_deduction(
        gross_salary, basic_da_percent, current_nps_percent
    )
    
    current_taxable_income = gross_salary - standard_deduction - current_nps_deduction
    current_tax, current_breakdown = calculate_tax_new_regime(current_taxable_income)
    
    # Apply marginal relief if applicable
    marginal_relief = calculate_marginal_relief(current_taxable_income, current_tax)
    if marginal_relief > 0:
        current_tax -= marginal_relief
        current_breakdown.append(("Marginal Relief", -marginal_relief))
    
    results["current"] = {
        "gross_salary": gross_salary,
        "standard_deduction": standard_deduction,
        "nps_deduction": current_nps_deduction,
        "taxable_income": current_taxable_income,
        "tax": current_tax,
        "tax_breakdown": current_breakdown,
        "nps_percent": current_nps_percent,
    }
    
    # Find optimal NPS percentage (up to 10%)
    min_tax = current_tax
    optimal_nps_percent = current_nps_percent
    optimal_taxable_income = current_taxable_income
    optimal_tax_breakdown = current_breakdown
    optimal_nps_deduction = current_nps_deduction
    
    for test_nps_percent in range(int(current_nps_percent) + 1, 11):
        test_nps_deduction = calculate_employer_nps_deduction(
            gross_salary, basic_da_percent, test_nps_percent
        )
        
        test_taxable_income = gross_salary - standard_deduction - test_nps_deduction
        test_tax, test_breakdown = calculate_tax_new_regime(test_taxable_income)
        
        # Apply marginal relief if applicable
        test_marginal_relief = calculate_marginal_relief(test_taxable_income, test_tax)
        if test_marginal_relief > 0:
            test_tax -= test_marginal_relief
            test_breakdown.append(("Marginal Relief", -test_marginal_relief))
        
        if test_tax < min_tax:
            min_tax = test_tax
            optimal_nps_percent = test_nps_percent
            optimal_taxable_income = test_taxable_income
            optimal_tax_breakdown = test_breakdown
            optimal_nps_deduction = test_nps_deduction
    
    results["optimized"] = {
        "gross_salary": gross_salary,
        "standard_deduction": standard_deduction,
        "nps_deduction": optimal_nps_deduction,
        "taxable_income": optimal_taxable_income,
        "tax": min_tax,
        "tax_breakdown": optimal_tax_breakdown,
        "nps_percent": optimal_nps_percent,
    }
    
    results["savings"] = current_tax - min_tax
    results["recommended_nps_percent"] = optimal_nps_percent
    
    return results

def get_effective_tax_rate(gross_salary, tax_payable):
    """Calculate effective tax rate"""
    if gross_salary == 0:
        return 0
    return (tax_payable / gross_salary) * 100

def generate_tax_chart_data(gross_salary, basic_da_percent=50):
    """
    Generate data for tax chart visualization
    
    Args:
        gross_salary: Annual gross salary
        basic_da_percent: Basic + DA as percentage of gross salary
        
    Returns:
        Dictionary with chart data for different NPS percentages
    """
    nps_percentages = list(range(0, 11))  # 0% to 10%
    tax_amounts = []
    savings = []
    effective_rates = []
    
    standard_deduction = calculate_standard_deduction(gross_salary)
    
    # Calculate tax for each NPS percentage
    for nps_percent in nps_percentages:
        nps_deduction = calculate_employer_nps_deduction(
            gross_salary, basic_da_percent, nps_percent
        )
        taxable_income = gross_salary - standard_deduction - nps_deduction
        tax, _ = calculate_tax_new_regime(taxable_income)
        
        # Apply marginal relief if applicable
        marginal_relief = calculate_marginal_relief(taxable_income, tax)
        if marginal_relief > 0:
            tax -= marginal_relief
        
        tax_amounts.append(tax)
        effective_rates.append(get_effective_tax_rate(gross_salary, tax))
    
    # Calculate savings compared to 0% NPS
    base_tax = tax_amounts[0]
    for tax in tax_amounts:
        savings.append(base_tax - tax)
    
    return {
        "nps_percentages": nps_percentages,
        "tax_amounts": tax_amounts,
        "savings": savings,
        "effective_rates": effective_rates,
    }

def format_currency(amount):
    """Format amount as Indian currency"""
    if amount >= 10000000:  # 1 crore or more
        return f"₹{amount/10000000:.2f} Cr"
    elif amount >= 100000:  # 1 lakh or more
        return f"₹{amount/100000:.2f} L"
    elif amount >= 1000:  # 1 thousand or more
        return f"₹{amount/1000:.2f} K"
    else:
        return f"₹{amount:.2f}" 