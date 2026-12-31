# Hon — Portfolio Audit

## Elevator pitch

Hon shows students how a missing fee or dividend changes investment returns. Compare two records, open the source rows and check the math behind each discrepancy.

## Inspiration

A brokerage statement and a personal spreadsheet can describe the same portfolio yet disagree about its performance. A student who sees a higher return may credit their investment strategy when the spreadsheet simply dropped a fee. Hon helps people investigate that gap before drawing a conclusion.

## What it does

Hon compares two versions of a portfolio under the same opening balance and market prices. Users can inspect the original rows, see when the two return curves diverge and measure each discrepancy in percentage points. The interface works in Spanish and English.

## How it works

Python reads CSV and Excel directly. For optional PDF input, pdfplumber extracts text and NVIDIA Nemotron 3.5 Lightning converts it into dated transactions with page references and opening and closing balances. The web app requires explicit consent before sending PDF text to NVIDIA. The language model has no role in calculating investment performance.

The reconciliation engine checks trade arithmetic, checks holdings and cash when balances are supplied, and blocks comparisons with rejected records. It links returns across end-of-day cash flows. It then replaces each differing group of transactions in date and asset order, recalculating the return after each replacement. This lets users trace the reported effect to specific evidence.

## What we tested

All data and prices are synthetic. The reference case covers January 1–4, 2025. Both records start with USD 1,000, buy two shares at USD 100 and receive a USD 100 deposit. Only record A includes a USD 1 fee. A manual calculation gives 2.810634% for A and 2.910714% for B. The CSV comparison and one live PDF extraction both reproduced the +0.100080 percentage point gap. Comparing A with itself produced zero.

A second example covers January 1–31, 2025. It includes an omitted dividend, a different sale price and an incorrect standalone fee. Hon identified all three planted differences and measured a combined impact of −1.268437 percentage points. These are reconciliation exercises using known inputs. They do not predict future performance.

## Challenges and limits

A balanced statement can still contain compensating errors. Model extraction can miss or invent rows, and one successful PDF extraction cannot establish accuracy across brokers. Users should verify dates, amounts, page references and market prices against original sources. Hon assumes one currency, supplied prices and end-of-day deposits and withdrawals. The allocation among differences depends on replacement order. Neither record is automatically treated as correct. This is an educational tool.

## What comes next

Evaluate more statement layouts, measure extraction errors field by field and let people review extracted amounts next to their source pages before running the audit.

## Built with and credits

Python, Flask, Waitress, JavaScript, SVG, HTML, CSS, openpyxl, xlrd, pdfplumber, NVIDIA Nemotron 3.5 Lightning, ReportLab and xlwt. The synthetic records and scenario prices were created for Hon. OpenAI Codex assisted with code, tests, interface design and documentation.

## Try it

- [Public repository and setup](https://github.com/EliaquimTek/Hon)
- [Reproduction steps and reference calculations](https://github.com/EliaquimTek/Hon/blob/main/EVALUATION.md)
- [Project cover](cover.png)

Run the dashboard in English. Open the first difference to inspect the missing dividend. Select **New audit** and **One-dollar fee**, then try **Identical records** as a control. These three runs require no model credentials.
