"""Compound interest calculator.

Example:
    python src/compound_interest.py 15847 7.34 --years 8 --months 7 --freq 12
"""
import argparse
from decimal import ROUND_HALF_UP, Decimal


def compound_interest(principal, annual_rate_pct, years=0, months=0, periods_per_year=12):
    """Return (final_amount, total_interest) using A = P * (1 + r/n) ** (n*t)."""
    if principal < 0 or annual_rate_pct < 0 or years < 0 or months < 0:
        raise ValueError("principal, rate, years and months must be non-negative")
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive")

    p = Decimal(str(principal))
    rate = Decimal(str(annual_rate_pct)) / 100
    n = Decimal(periods_per_year)
    t = Decimal(years) + Decimal(months) / 12

    amount = p * (1 + rate / n) ** (n * t)
    cents = Decimal("0.01")
    amount = amount.quantize(cents, rounding=ROUND_HALF_UP)
    return amount, amount - p.quantize(cents, rounding=ROUND_HALF_UP)


def main():
    parser = argparse.ArgumentParser(description="Calculate compound interest.")
    parser.add_argument("principal", type=float, help="Principal amount, e.g. 15847")
    parser.add_argument("rate", type=float, help="Annual interest rate in percent, e.g. 7.34")
    parser.add_argument("--years", type=int, default=0, help="Whole years (default 0)")
    parser.add_argument("--months", type=int, default=0, help="Additional months (default 0)")
    parser.add_argument("--freq", type=int, default=12,
                        help="Compounding periods per year (default 12 = monthly)")
    args = parser.parse_args()

    amount, interest = compound_interest(
        args.principal, args.rate, args.years, args.months, args.freq
    )
    print(f"Principal:      ${Decimal(str(args.principal)):,.2f}")
    print(f"Rate:           {args.rate}% (compounded {args.freq}x/year)")
    print(f"Term:           {args.years} years {args.months} months")
    print(f"Final amount:   ${amount:,.2f}")
    print(f"Total interest: ${interest:,.2f}")


if __name__ == "__main__":
    main()