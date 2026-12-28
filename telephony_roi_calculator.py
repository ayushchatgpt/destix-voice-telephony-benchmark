#!/usr/bin/env python3
"""
DestiX AI Illustrative Parametric Telephony Cost Estimator CLI (v2.1.0)
WARNING: Uses illustrative parametric cost assumptions only, NOT audited
client ROI figures.
Principal Investigator: Ayush Meena (https://ayush.company)
Copyright (c) 2026 DestiX AI. Released under the MIT License.
"""

import argparse


CURRENCIES = {
    "USD": {"symbol": "$", "rep_salary": 42000, "destix_min": 0.045, "saas_min": 0.22, "setup": 8500},
    "GBP": {"symbol": "£", "rep_salary": 32000, "destix_min": 0.038, "saas_min": 0.18, "setup": 7000},
    "EUR": {"symbol": "€", "rep_salary": 38000, "destix_min": 0.042, "saas_min": 0.20, "setup": 8000},
    "AED": {"symbol": "AED ", "rep_salary": 96000, "destix_min": 0.16, "saas_min": 0.80, "setup": 28000},
    "INR": {"symbol": "₹", "rep_salary": 420000, "destix_min": 4.80, "saas_min": 18.50, "setup": 120000},
}


def calculate_roi(currency: str, monthly_minutes: int, reps: int):
    cfg = CURRENCIES.get(currency.upper(), CURRENCIES["USD"])
    annual_minutes = monthly_minutes * 12

    human_cost = reps * cfg["rep_salary"]
    saas_cost = annual_minutes * cfg["saas_min"]
    destix_telephony = annual_minutes * cfg["destix_min"]
    destix_total_year1 = destix_telephony + cfg["setup"]

    annual_savings_human = max(0, human_cost - destix_total_year1)
    annual_savings_saas = max(0, saas_cost - destix_total_year1)
    roi_multiplier = round(human_cost / destix_total_year1, 1) if destix_total_year1 > 0 else 0.0

    print("=" * 70)
    print(f"  DESTIX AI ILLUSTRATIVE COST SCENARIO MODEL (NON-EMPIRICAL)")
    print(f"  Jurisdiction Currency: {currency.upper()}")
    print(f"  Monthly Call Minutes:  {monthly_minutes:,}")
    print(f"  Displaced Human Reps:  {reps}")
    print("=" * 70)
    print(f"  Current Human Payroll / Year:   {cfg['symbol']}{human_cost:,.0f}")
    print(f"  Generic SaaS Wrappers / Year:   {cfg['symbol']}{saas_cost:,.0f}")
    print(f"  DestiX AI Year 1 Total:         {cfg['symbol']}{destix_total_year1:,.0f}")
    print(f"    - Pass-Through Telephony:     {cfg['symbol']}{destix_telephony:,.0f}")
    print(f"    - Turnkey Sprint Setup:       {cfg['symbol']}{cfg['setup']:,.0f}")
    print("-" * 70)
    print(f"  PROJECTED HURDLE RATE ROI:      {roi_multiplier}x")
    print(f"  NET ANNUAL SAVINGS (vs Human):  {cfg['symbol']}{annual_savings_human:,.0f}")
    print(f"  NET ANNUAL SAVINGS (vs SaaS):   {cfg['symbol']}{annual_savings_saas:,.0f}")
    print("=" * 70)
    print("  Wholesale Pass-Through Mandate: 0% Markup on Carrier Minutes")
    print("  Principal Architect: Ayush Meena | https://ayush.company/tools/roi-calculator")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DestiX AI Enterprise ROI Calculator")
    parser.add_argument("--currency", type=str, default="USD", choices=["USD", "GBP", "EUR", "AED", "INR"])
    parser.add_argument("--minutes", type=int, default=25000, help="Monthly call volume in minutes")
    parser.add_argument("--reps", type=int, default=6, help="Human sales/telecalling reps displaced")
    args = parser.parse_args()
    calculate_roi(args.currency, args.minutes, args.reps)
