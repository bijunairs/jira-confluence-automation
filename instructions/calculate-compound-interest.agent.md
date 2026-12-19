- Use `src/compound_interest.py` for any compound interest question: final amount, total interest, or verifying a manual calculation.
  + Triggers: principal + annual rate + term (years/months) + compounding frequency.
  + Do not calculate by hand or mentally - always run the script.
  + Not for simple interest, loan amortization, or recurring deposits - script covers lump-sum principal only.
- Collect inputs before running:
  + Principal (required), annual rate in percent (required).
  + Term as years and/or months (default 0 each).
  + Compounding frequency per year (default 12).
  + If principal or rate is missing, ask the user - do not assume.
- Map compounding wording to `--freq`:
  + annually → `1`, semi-annually → `2`, quarterly → `4`, monthly → `12`, weekly → `52`, daily → `365`.
- Convert term to `--years` and `--months` - keep them separate, never convert months to decimal years.
  + "8 years and 7 months" → `--years 8 --months 7`.
  + "30 months" → `--months 30` (script handles it).
- Invoke from project root:
  + `python src/compound_interest.py <principal> <rate_percent> [--years N] [--months N] [--freq N]`
  + Example: `python src/compound_interest.py 15847 7.34 --years 8 --months 7 --freq 12`
  + Pass rate as percent (`7.34`), not decimal (`0.0734`).
  + Pass principal without currency symbols or thousands separators.
- Expected output (example above):
  ```
  Principal:      $15,847.00
  Rate:           7.34% (compounded 12x/year)
  Term:           8 years 7 months
  Final amount:   $29,697.95
  Total interest: $13,850.95
  ```
- Present results to the user:
  + Lead with final amount and total interest in bold, using values exactly as printed by the script.
  + Then show inputs used: principal, rate, term, compounding frequency.
  + Show formula `A = P(1 + r/n)^(nt)` with substituted values (`r/n`, `nt`) when the user asks to "show" or "verify" the calculation.
  + Keep the currency format `$12,345.67` - two decimals, thousands separators.
  + State any assumptions made (e.g. default monthly compounding).
- Error handling:
  + Script raises `ValueError` for negative values or non-positive `--freq` - report the message and ask for corrected input.
  + Invalid argument types (e.g. text for principal) → argparse usage error; fix the command and rerun.
- Reuse in code: `from compound_interest import compound_interest` → returns `(final_amount, total_interest)` as `Decimal` rounded to cents.