# Hon — How much can one missing dollar change reported returns?

Students and individual investors can use Hon to check whether a spreadsheet agrees with a brokerage statement. Hon identifies the affected records and shows how each difference changes the reported time-weighted return. It is an educational reconciliation tool and gives no investment recommendations.

## Try it without an account

[Watch the 92-second walkthrough](https://raw.githubusercontent.com/EliaquimTek/Hon/main/competition/Hon-demo.mp4) · [English captions](competition/Hon.en.srt)

The video uses synthetic examples, rendered views of Hon and AI narration generated with OpenAI Sound. Choose **Gap** to isolate the difference over time, then expand a row to inspect both records. The optional **Market** panel retrieves daily closing prices from Yahoo Finance for US stocks and ETFs in USD. It excludes the current UTC day. Its first-to-last price change excludes dividend income. This separate reference does not feed the synthetic examples or the return calculation. No live provider access is needed to reproduce the results.

For the web dashboard, use Python 3.10+ in a fresh virtual environment from the repository root.

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -v
python app.py
```

Open [Hon in English](http://127.0.0.1:8765/?lang=en). Select **New audit** to change scenarios or compare files. No key is needed for any built-in example. Stop the local server with Ctrl+C.

The opening scenario uses [synthetic January records](ejemplos/enero). B omits a USD 90 dividend, records a sale of 20 shares at USD 52 instead of USD 53 and records a USD 40 fee instead of USD 20. Both receive a USD 1,000 deposit on January 15. With USD 10,000 starting cash, A is worth USD 10,400 before the deposit and USD 11,945 at the end. B is worth USD 10,310 before the deposit and USD 11,815 at the end. Check A using (10400 / 10000 × 11945 / 11400 − 1) × 100 and B using (10310 / 10000 × 11815 / 11310 − 1) × 100.

Run from the repository root with Python 3.10 or newer. The CSV demo uses only the standard library. The second command is a control using identical inputs.

```sh
python main.py ejemplos/a.csv ejemplos/b.csv --mercado ejemplos/mercado.json
python main.py ejemplos/a.csv ejemplos/a.csv --mercado ejemplos/mercado.json
```

The Spanish output identifies accepted transactions (aceptadas), rejections (rechazos), purchases (compra) and fees (comisión). To run all tests in a fresh virtual environment, install the dependencies first. The tests simulate model responses.

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -v
```

## Optional live AI experiment

Use the [setup guide](README.md) to set NVIDIA_API_KEY privately. The command sends the entire extracted PDF text to NVIDIA and may incur charges. Use only the synthetic statement.

```sh
python ejemplos/crear_pdf.py
python main.py data/inbox/hon_demo.pdf ejemplos/b.csv --mercado ejemplos/mercado.json --nvidia
```

pdfplumber reads each page. NVIDIA Nemotron 3.5 Lightning converts Spanish text to transactions, page references and balances. Python checks trade amounts, reconstructs positions and verifies final cash against extracted balances. Rejections block comparison. Python calculates the returns with decimal arithmetic.

## Reference and results

All data and prices are synthetic. Both records start with USD 1,000 on January 1, 2025, buy two NVDA shares at USD 100 on January 2 and receive a USD 100 deposit at the January 3 close. A includes a USD 1 fee and B omits it. Shares close at USD 110 on January 3 and USD 115 on January 4. Assume no other fees, taxes, slippage or currency conversion.

| Independent check | A | B |
|---|---:|---:|
| Final cash | 899 | 900 |
| Value before deposit | 1,019 | 1,020 |
| Value after deposit | 1,119 | 1,120 |
| Final value | 1,129 | 1,130 |
| Time-weighted return | 2.810634% | 2.910714% |

Linking returns across the deposit excludes the deposit from investment gains. For A calculate (1019 / 1000 × 1129 / 1119 − 1) × 100. For B calculate (1020 / 1000 × 1130 / 1120 − 1) × 100.

| Experiment | Observed difference in percentage points |
|---|---:|
| Identical CSV inputs | 0.000000 |
| CSV B minus reference CSV A | +0.100080 |
| CSV B minus live PDF extraction on December 31, 2026 | +0.100080 |

The live run accepted two movements, rejected none and reconstructed two shares and USD 899 cash. The fee discrepancy appeared on page 1 versus row 2. This single synthetic document cannot establish accuracy across brokers.

## Risks and attribution

- Errors may cancel out or the model may misread both balances and trades. Verify pages, dates, amounts and fees against original documents. The sign of the difference cannot determine which record is correct.
- The method assumes a single currency, common starting balances, supplied prices and end-of-day external flows. Effects of multiple discrepancies can depend on the order in which date and instrument groups are replaced. Scanned pages without extractable text are unsupported.
- The examples were created for Hon. Python, openpyxl, xlrd, pdfplumber and NVIDIA Nemotron support the application. ReportLab and xlwt generate fixtures. OpenAI Codex assisted with implementation, testing and documentation. See the [project history](https://github.com/EliaquimTek/Hon/commits/main/) for contributions.
