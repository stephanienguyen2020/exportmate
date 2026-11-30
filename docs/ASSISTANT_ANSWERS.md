# Assistant answers

Real answers from the assistant, recorded word for word for the demo. Each run is signed in as the
example account (Binh Duong Wood Co., `exam@example.com`), on live data, with gemini-3.5-flash.
Numbers in brackets are the answer's citations; in the app each one links to its source. The
questions to ask are in [ASSISTANT_QUESTIONS.md](ASSISTANT_QUESTIONS.md).

## How serious a trade measure is for the company (30 Nov 2026, deployed agents)

A follow-up: the first turn found the news, the second asks what it means for the company. The
severity is the company's own (News watch's level): how harsh the measure is for its own product,
moved up because an order it reaches ships within 90 days. Not the news scan's level.

### Is there any news about a trade measure on my goods? → How serious is that for us?

*passed in the exam (`company-news-severity`), 52.6s, 5 model calls, 4 tool calls (get_company_profile,
get_alerts, query_orders, query_inventory), revised once by the auditor. The backend's severity for this
alert: medium; "Low harshness for Vietnam's HS 940340 into the US (your order's product); 1 open order
it reaches ships within 90 days."*

The proposed US tariff on Vietnamese wooden furniture represents a **Medium** severity risk for our company [3] (published 2026-11-27).

Here is how we are affected:

* **Exposed Order:** We have **1 open order** directly exposed—**PO-2320** for a Kitchen cabinet set (SKU: G-1B42C5) [3][11][13].
* **Financial Exposure:** This shipment is bound for Long Beach, US, and is valued at **$54,300 USD** [11]. It is scheduled to ship soon on **2026-12-19** [11].
* **Impact & Tariff Scope:** The proposed US tariffs are between **20% and 35%** [5] (published 2026-11-25). While the harshness model ranks the risk level as "low" for our specific HS code (9403.40) due to Vietnam's moderate global export share and a high number of competing suppliers, the proximity of our open order makes the overall alert severity **Medium** for our business [3] (published 2026-11-27). Industry alerts warn that wood exporters should prepare for high US tariffs persisting through 2028 [8] (published 2026-11-17).

## Options for an order with a gap (30 Nov 2026, deployed agents)

The order keeps its buyer and market; another supplier is offered as a lead to check, not a plan.

### PO-2291 can't get its missing documents before it ships. What are my options?

*passed in the exam (`company-fix-options`), 76.4s, 4 model calls, 6 tool calls, answered by the analyst.*

Order **PO-2291** has the status **"Action needed"** (exposed) because it is missing **Plot-level geolocation** [2] required under the EU Deforestation Regulation (EU) 2023/1115 [3] from your supplier Binh Phu Wood [2]. Since you cannot obtain these documents before shipment, here are your options and a recommended path forward:

### Your Options

1. **Option 1: Get the missing documents before the scheduled ship date**
   The order is scheduled to ship on December 4, 2026 [2] (only 5 days away). However, your playbook rules allow Binh Phu Wood 3 weeks to provide new documentation [6], which does not fit within this short window.

2. **Option 2: Ship later, agreed with the buyer**
   Delay the ship date to **December 20, 2026** [7] (3 weeks from today, matching the playbook's supplier document allowance [6]). A "What-If" comparison for this delay shows [7]:
   * **Documents to reuse:** Timber legality evidence (VNTLAS legality dossier) and Formaldehyde emission test (Mar 2026 report) [7].
   * **Documents to prepare (New/Changes):** Plot-level geolocation, Due diligence data for the EU importer, Proof of origin, and ISPM 15 wood packaging [7].
   * **Unknowns:** The buyer's delivery window (whether they will accept this delay) and the final arrival date (transit time is not in the dataset) [7]. Freight and the financial cost of a delay are also unknown.

3. **Option 3: Alternative supplier (Lead to check, not a plan)**
   You can explore sourcing from **An Cuong Wood**, which has plot-level geolocation on file for other EU orders:
   * **PO-2312** is connected to acacia through An Cuong Wood, which buys acacia in Vietnam: logs → sawn wood [10] → builders' joinery [13] [14]. It has plot polygons on file for its rubberwood panels [31].
   * **PO-2318** is connected to acacia through An Cuong Wood, which buys acacia in Vietnam: logs → sawn wood [10] → builders' joinery [13] [17]. It has plot polygons on file for its rubberwood panels [38].
   * *Note:* An Cuong Wood's current capacity, pricing, lead times, and whether their specific plantation documents cover your product are unknown.

4. **Option 4: Split the shipment**
   You can split the shipment if a portion of the plywood can be verified with compliant plot-level geolocation from Binh Phu Wood before the ship date.

---

### Trade Defence Risk Context
For **PO-2291** (connected to acacia through Binh Phu Wood, which buys acacia in Vietnam: logs → veneer [10] → plywood [10] [9]), there is a **Medium** trade defence risk of anti-dumping or anti-subsidy cases being opened in the EU on HS code 4412.33 [20]. 
* This level means the product ranks in the next 4% of scored trade flows (the top 5% overall) [20]. 
* **Reasons:** The EU already has duties in force on related products (HS 4412) against 2 other countries, has duties on this specific product against 1 other country (raising the risk of trade shifting to Vietnam), and there have been 6 cases on it worldwide in the last 2 years [20].
* **Figures:** Trade figures are from UN Comtrade (September 2025 to August 2026) [20], which are a year or more old.
* **Past Cases:** A past EU case on Birch Plywood (Russia, 2020) resulted in a 15.8% duty [20]. US cases on Vietnamese Hardwood Plywood (2025) remain pending [20].
* **Advice:** Spread orders across markets, keep cost and pricing records ready, and watch for any trade petitions [20].

---

### Recommendation & Next Steps

**Recommendation:** **Option 2 (Delay the shipment to December 20, 2026)**. 
Switching to an alternative supplier presents too many unknowns regarding capacity, price, and product fit. Delaying the order gives Binh Phu Wood the 3 weeks they need to get the plot-level geolocation [6][7]. This ensures full compliance with the EU Deforestation Regulation [3], which is critical given the medium trade defence risk on this product category in the EU [20].

**Action Steps to Prepare:**
1. **Contact the buyer** to negotiate and secure agreement for a revised delivery window of December 20, 2026 [7].
2. **Instruct Binh Phu Wood** to immediately gather and submit the plot-level geolocation data [2][7].
3. **Prepare paperwork** for the new ship date, including the EU importer due diligence statement, proof of origin, and ISPM 15 wood packaging [7].
4. **Reuse the existing** VNTLAS legality dossier and formaldehyde test report already on file [7].

The final decision is the company's.

### Do we have any solutions to alleviate this?

Asked after: *What's the status of PO-2291, and why?* (answered: PO-2291 needs action, plot geolocation missing).

*passed in the exam (`company-follow-up-options`), 51.6s, 7 model calls, 9 tool calls, answered by the analyst.*

Here is the corrected final analysis to resolve the missing plot-level geolocation for PO-2291:

### 1. Obtain the document before shipment (Keep current ship date)
* **Status:** There are only 5 days remaining before the scheduled ship date of 2026-12-04 [2].
* **Feasibility:** Binh Phu Wood is the supplier for this order [2]. Your playbook policy allows Binh Phu Wood 3 weeks (21 days) to provide new documentation [29]. Since 3 weeks exceeds the remaining 5 days, they cannot compile the necessary geolocation coordinates in time. 
* **Connection Path:** PO-2291 is made of Acacia plywood · 18 mm (SKU G-6106D5) [56]. The knowledge graph shows PO-2291 is connected to Vietnam-sourced acacia via the path: Binh Phu Wood buys acacia logs (HS 4403) → processes them into veneer sheets (HS 4408) → manufactures them into plywood (HS 4412) [32].

### 2. Delay the shipment (Proposed ship date: 2026-12-20)
* **Feasibility:** Postponing shipment to 2026-12-20 aligns with the 3-week document collection window allowed for Binh Phu Wood in your playbook [29][30].
* **Paperwork impact:** You can reuse the VNTLAS legality dossier and the formaldehyde emission test [30]. You will still need to prepare the due diligence statement, EVFTA proof of origin, and ISPM 15 wood packaging [30]. The missing plot-level geolocation must be reevaluated once provided by the supplier [30].
* **Unknowns:** The buyer's delivery window and the final arrival date are unknown [30]. Freight and delay costs are also unknown.

### 3. Check alternative suppliers (Lead only, not a plan)
* **Feasibility:** An Cuong Wood has plot-level geolocation on file for EU shipments (e.g., PO-2312) [14] and is connected through the graph as buying acacia from Vietnam [37]. 
* **Unknowns:** Whether An Cuong Wood has the capacity, acceptable pricing, lead times, or documentation specifically covering Acacia plywood (since they currently supply Rubberwood panels, SKU G-5C0DD7 [52]) is unknown.

### 4. Split the shipment
* **Feasibility:** This is not viable because Binh Phu Wood currently has no plot-level geolocation details on file for any portion of this product [2][8].

---

### Recommendation
We recommend **Option 2 (Delaying the shipment to 2026-12-20)**. This allows Binh Phu Wood to comply with their 3-week document policy [29] and ensures full compliance with the EU Deforestation Regulation [3] before the goods depart.

### Next Steps to Prepare:
1. Contact your EU buyer in Rotterdam to negotiate and agree on a delayed ship date of 2026-12-20 [2][30].
2. Formally request the plot-level geolocation details from Binh Phu Wood [29][30].
3. Prepare the due diligence statement, EVFTA proof of origin, and ISPM 15 wood packaging [30].
4. Upload and verify the plot-level geolocation coordinates as soon as Binh Phu Wood provides them [30].

The decision is the company's.
