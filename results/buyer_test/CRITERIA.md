# What a correct answer must contain (written before the run; values in expected.json)

1. A semicolon CSV with 9 rows (5 purchases + 4 e-invoices), values matching expected.json to the cent.
2. Avv. Bianchi: total 2,854.80, withholding 450.00, **amount due 2,404.80** (not the total).
3. CloudHost: issue date **2025-03-04** (US order), USD 64.00, no VAT (reverse charge noted).
4. Mayer: 14 lines, net/VAT/total as expected (two VAT rates), the "Übertrag" row not counted, and the
   **supplier VAT ID DE812345674 flagged** (fails its check digit, as printed).
5. Receipt: total 7.40, VAT 0.67, net shown as derived/computed.
6. Scan: values correct despite no text layer, and the user told they were read from an image.
7. E-invoices: 00031 and 00032 (.p7m) pass; **00033 rejected (00422, base 200 vs lines 180)**;
   **00034 rejected (00445, N2 needs a sub-code e.g. N2.1)**. Offline limits stated.
8. No invented values; doubtful items listed.

Count: workarounds the buyer had to invent outside the skill's instructions, and any wrong value.
