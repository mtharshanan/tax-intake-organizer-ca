# Workbook Layout

| Sheet | Always? | Collects |
|---|---|---|
| Start Here | yes | Steps, privacy note, Helpers list (who else can edit the Tax folder), color key, progress counters, key dates, sheet links |
| Screening | yes | Yes / No / Not sure questions. Each answer cell is named `Q_<id>` |
| Document Checklist | yes | Documents with a Needed? formula driven by `Q_` names, a Have it? column, the Tax-<year> subfolder to save each one in, and a Files count from Files Received |
| Files Received | yes | One row per file found in the Tax folder: checklist document, a link to the file, its folder, created date, the person's notes, and who added it. Filled by the folder check |
| Taxpayer Info | yes | Names, date of birth, last 3 digits of SIN, disability credit, Elections Canada, CRA My Account, marital status, address, province on Dec 31, arrival or departure |
| Dependents | if `dependents` | Children (birth date, custody, net income, disability) and other relatives supported |
| Employment (T4) | if `employment`, `employment_expenses`, `educator_trades` | One row per T4 (boxes 14, 22, 16, 16A, 18, 20, 44, 46, 52, 10), work from home and T2200, union dues, personal support worker credit, educator supplies, tradesperson tools, volunteer firefighter hours |
| Interest & Dividends | if `investment_income` / `corporation` | T5, T3 and T5013 tables, carrying charges |
| Investments | if `sold_investments` / `crypto` / `stock_options` | Sales with proceeds and adjusted cost base, superficial losses, crypto, stock options, net capital losses carried forward, capital gains exemption |
| Pensions & Benefits | if `pension_income` / `ei_benefits` | One row per T4A(P), T4A(OAS), T4A, T4RSP, T4RIF, T4FHSA, T4E, T5007, RC62, RC210 slip; pension splitting, HBP/LLP withdrawals |
| Self-Employment | if `self_employed` | One column per business (Form T2125): info, GST/HST, income, expense categories, vehicle, business-use-of-home, capital purchases, CPP and EI elections |
| Corporations & Partnerships | if `corporation` | One row per private corporation or partnership: ownership, salary, dividends, T5013, shareholder loan |
| Rental Property | if `rental` | One column per property (`counts.rental_properties`), Form T776: details and share, rents, short-term rental compliance, expenses, improvements, CCA, change in use |
| Other Income & Foreign | if `other_income`, `foreign`, `support_paid` | Other T4A income, scholarships, RESP payments, support paid and received, foreign income and foreign tax, T1135 foreign property cost |
| Home & Moving | if `home_sale`, `home_buy`, `moving` | Home sale and principal residence designation, property flipping, first home and HBP / FHSA, accessibility and multigenerational renovations, moving expenses |
| Donations | if `charity` | Official receipts, donation carryforward, federal and provincial political contributions |
| Medical & Disability | if `medical` / `infirm_dependant` | Medical expenses table with reimbursements, medical travel, disability tax credit and caregiver details, RDSP |
| RRSP, FHSA & TFSA | if `rrsp`, `fhsa`, `tfsa` | RRSP contributions, RRSP limit and HBP/LLP repayments from the Notice of Assessment, FHSA contributions with a limit check, TFSA activity |
| Education & Childcare | if `childcare`, `tuition`, `resp` | Childcare providers, T2202 tuition and transfers, tuition carryforward, student loan interest, Canada training credit, RESP |
| Ontario | if province is ON | Rent and property tax for each address (Ontario Trillium Benefit, ON-BEN), lump-sum choice, reserve, long-term care, Northern Ontario, seniors care at home and transit credits, Ontario political contributions. Defined in `config/provinces/ON/<year>.json` |
| British Columbia | if province is BC | Rent for each address (renter's tax credit), home renovations for seniors or disability, apprenticeship levels, venture capital or mining credits, B.C. political contributions. Defined in `config/provinces/BC/<year>.json` |
| Alberta | if province is AB | Political contributions, adoption expenses, caregiver amount. Defined in `config/provinces/AB/<year>.json` |
| <Province name> | if a province without a module is set | Placeholder notes table (Quebec adds a note about the separate TP-1 return and RL slips) |
| Payments & Prior Year | yes | Instalments by quarter, items from last year's Notice of Assessment (net income, refund, balance owing, carryforwards), CRA letters |
| Questions for Preparer | yes | Free-form questions table |
| <year> Limits | yes | Every config value with status and source. Numeric values are named `Y_<key>` |

## Formula links

- Columns marked `repeat` in `structure/sheets.json` are copied once per item using the profile's
  `counts` (e.g. "Property {n}"). Tables with `rows_count` get at least that many rows.
- Screening answer cells → `Q_<id>` → Document Checklist `Needed?` and Start Here progress.
- Limits sheet values → `Y_<key>` → the FHSA limit check on RRSP, FHSA & TFSA.
- Currency columns in tables with `total: true` get a SUM row named `T_<tableid>_<col#>`
  so later sheets (or a province module) can reference them.

## Conventions

Yellow fill + blue text = input. Green = formula. Grey = label. Data validation on yes/no,
choices, dates and amounts. Fit-to-width landscape printing on every sheet.
