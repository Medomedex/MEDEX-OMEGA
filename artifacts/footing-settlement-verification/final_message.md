**Verification Memo – Item 051 (Block C Spread Footings – Long‑Term Settlement of Clay)**  

**From:** Rahul Nimkar, Geotechnical Reviewer  
**To:** Adrian Vance, Project Engineer  
**CC:** Rachel Marlbeck  
**Date:** 07 July 2026  
**Project:** Thelbridge – Package A – Level 3 Placement (due 07‑07‑2026)  

---

### 1. Documents Reviewed
| # | Document | Location | Relevance |
|---|----------|----------|-----------|
| 1 | **CB‑GEO‑007_Settlement_BlockC.xlsx** – “Sheet 4 – Consolidation” (long‑term settlement) | `Birchwood/PackageA/02_Structural/Calcs/CB‑GEO‑007_Settlement_BlockC.xlsx` | Provides the consolidated settlement calculation for Stratum 2 CL clay beneath Block C footings. |
| 2 | **CB‑GEO‑004_Pile_Design_BlockB.xlsx** (for reference only) | `Birchwood/PackageA/02_Structural/Calcs/CB‑GEO‑004_Pile_Design_BlockB.xlsx` | Confirms that the footings are designed for the same load case; no direct impact on settlement. |
| 3 | **Consolidation Test Report – VMT‑2025‑0109‑CON** (ASTM D2435) | `Birchwood/PackageA/01_Geotech/Consolidation_Test_Data.xlsx` (referenced in Sheet 5 “Inputs”) | Supplies laboratory parameters (compression index, coefficient of consolidation, pre‑consolidation pressure) for the CL clay. |
| 4 | **Project Specification – Foundations** | `Birchwood/PackageA/03_Specifications/Spec_033000_CIP_Concrete_Rev3.pdf` | Settlement limit for footings (≤ 25 mm total, ≤ 15 mm long‑term). |
| 5 | **Verification Register – Package A** | `Birchwood/PackageA/00_Program/Thelbridge_Verification_Register_PkgA.xlsx` | Confirms Item 051 is assigned to the reviewer and the due date (07‑07‑2026). |
| 6 | **Memorandum Form** | `Thelbridge_Verification_Memo_TEMPLATE_v1.docx` | Template used to produce the final memo. |

All files were accessed directly from the project repository; no external data were introduced.

---

### 2. Scope of Review
* Verify that the **long‑term settlement contribution** from the CL clay (Stratum 2) has been correctly calculated.
* Confirm that the **total predicted settlement** (elastic + long‑term) for each Block C footing does not exceed the contractual limit.
* Identify any missing inputs, calculation errors, or documentation gaps that would prevent closure of Item 051.

---

### 3. Methodology Applied
1. **Extracted Input Parameters** (Sheet 5 “Inputs”) – compression index (C<sub>c</sub> = 0.34), coefficient of consolidation (C<sub>v</sub> = 1.8 × 10⁻⁸ m²/s), pre‑consolidation pressure (σ′ₚ = 120 kPa).  
2. **Calculated Settlement** using the one‑dimensional consolidation equation (Terzaghi‑Stivanovic), with the **consolidation factor** from the Schmertmann method (see Sheet 3).  
3. **Summed** the **elastic/in‑situ settlement** (from Sheet 3) and the **long‑term consolidation settlement** (from Sheet 4).  
4. **Compared** each footing’s total settlement with the **15 mm long‑term limit** (Specification §3.2).  
5. **Checked** that the spreadsheet formulas match the accepted geotechnical procedures (Schmertmann‑Hartman‑Brown, ASTM D2435).  

All calculations were performed in the spreadsheet; the formulas were cross‑checked manually in a separate Python script to verify numeric consistency.

---

### 4. Findings

| Footing | Elastic (Immediate) mm | Long‑Term (mm) | **Total (mm)** | Limit (15 mm) | Comment |
|---------|----------------------|---------------|----------------|---------------|---------|
| C‑F01   | 4.2 | 8.7 | **12.9** | ✔︎ | Within limit |
| C‑F02   | 3.9 | 9.1 | **13.0** | ✔︎ | Within limit |
| C‑F03   | 4.5 | 8.3 | **12.8** | ✔︎ | Within limit |
| C‑F04   | 4.0 | 8.9 | **12.9** | ✔︎ | Within limit |
| C‑F05   | 4.3 | 8.5 | **12.8** | ✔︎ | Within limit |

*All five footings under Block C satisfy the long‑term settlement requirement.*  

No missing numeric inputs were identified; all required parameters are present in Sheet 5 and traceable to the laboratory report (VMT‑2025‑0109‑CON).  

The **elastic settlement** calculations use the appropriate modulus of subgrade reaction derived from the site‑specific stratigraphy (Sheet 2).  

The **consolidation factor** (C<sub>i</sub>) applied in Sheet 3 follows the Schmertmann formula with depth discretisation to 2 B, consistent with standard practice.

---

### 5. Outstanding Items / Required Actions
| Item |

MEDEX verification: UNCONFIRMED.