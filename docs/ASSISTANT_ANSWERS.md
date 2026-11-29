# Assistant answers

Real answers from the assistant, recorded word for word for the demo. Each run is signed in as the
example account (Binh Duong Wood Co., `exam@example.com`), on live data, with gemini-3.5-flash.
Numbers in brackets are the answer's citations; in the app each one links to its source. The
questions to ask are in [ASSISTANT_QUESTIONS.md](ASSISTANT_QUESTIONS.md).

## Options for an order with a gap (29 Nov 2026)

The order keeps its buyer and market; another supplier is offered as a lead to check, not a plan.

### PO-2291 can't get its missing documents before it ships. What are my options?

*passed in the exam (`company-fix-options`), 42.0s, 5 model calls, 6 tool calls, answered by the analyst.*

For **PO-2291**, which faces a gap for **Plot-level geolocation** under the EU Deforestation Regulation (EUDR) [2][3], you have several options:

### 1. Get the missing documents before the ship date
The order is scheduled to ship on **2026-12-04** [2], which is only 5 days away. Your playbook allows **Binh Phu Wood** a 3-week window to provide new documentation [6]. Because this 3-week allowance extends past the ship date, obtaining the documents before the current departure is not feasible.

### 2. Postpone shipment to a later date
You can negotiate a delay with your buyer to allow Binh Phu Wood time to collect the data. If you delay the shipment to **2026-12-20** (matching Binh Phu Wood's 3-week playbook window) [6][7]:
*   **Documents to reuse:** Timber legality evidence (VNTLAS legality dossier) and the Formaldehyde emission test report [7].
*   **Documents to prepare:** Due diligence data for the EU importer, EVFTA proof of origin, and ISPM 15 wood packaging [7].
*   **Unknowns:** Whether the buyer will accept this delivery window and the transit/arrival details [7] (associated freight or delay costs are also unknown).

### 3. Source from an alternative supplier (Lead to check)
Our knowledge graph shows that **An Cuong Wood** also buys acacia in Vietnam, which connects to EU orders via their sourcing chains [12][14][17]. Specifically, **An Cuong Wood** has valid plot-level geolocation documentation ("Plot polygons for 14 plantation lots") on file for other open EU shipments, such as PO-2312 [14][31] and PO-2318 [17][38]. 
*   *Note:* An Cuong Wood's capacity, pricing, lead times, and whether their existing geolocation files cover your specific plywood product are currently unknown.
*   *Sourcing connection paths:* PO-2291 connects to acacia bought by Binh Phu Wood [9]. PO-2312 and PO-2318 connect to acacia bought by An Cuong Wood [14][17].

### 4. Split the shipment
If Binh Phu Wood can successfully map geolocations for a portion of the timber plots in time, you could split the shipment to send the compliant portion on schedule, holding back the rest.

---

### Trade Defense Context
Note that this product (HS 4412.33) carries a **medium** trade defense risk level for Vietnam-to-EU shipments [20]. While not in the absolute highest bracket, there have been 6 similar cases worldwide in the past 2 years, and existing EU duties on HS 4412 against other countries increase the risk of trade shifting to Vietnam [20] (Source: UN Comtrade, figures from 2025-09 to 2026-08 [20]).

---

### Recommendation & Next Steps
We recommend **Option 2 (Postpone the shipment to 2026-12-20)**. Sourcing from An Cuong Wood (Option 3) requires verifying new contracts, prices, and product compatibility, which is unlikely to succeed in under 5 days. Postponing keeps your existing supplier relationship while respecting the 3-week playbook guideline [6].

**To execute this recommendation:**
1.  Contact the buyer immediately to request a delivery extension to late December.
2.  Instruct Binh Phu Wood to gather and transmit the plot-level geolocation coordinates within their 3-week allowance [6].
3.  Prepare the due diligence statement and EVFTA proof of origin for the new ship date [7].

*The final decision on how to proceed rests with the company.*

### Do we have any solutions to alleviate this?

Asked after: *What's the status of PO-2291, and why?* (answered: PO-2291 needs action, plot geolocation missing).

*passed in the exam (`company-follow-up-options`), 40.5s, 5 model calls, 7 tool calls, answered by the analyst.*

To resolve the missing plot-level geolocation for **PO-2291** (which is connected to Vietnam-sourced acacia logs through Binh Phu Wood's material chain: logs → veneer → plywood [12], required under EU Deforestation Regulation [1][3]), here are the available solutions and a recommended path forward:

### Option 1: Obtain the missing geolocation before the current ship date
* **Feasibility:** Extremely low. The order is scheduled to ship on **2026-12-04** [1]. Since today is 2026-11-29, this leaves only 5 days [25]. Your company playbook allows **Binh Phu Wood** 3 weeks to provide new documentation [9], making it highly unlikely they can deliver it in time.

### Option 2: Delay shipment (Recommended)
You can negotiate with the buyer to postpone the ship date (for example, to **2027-01-04** [10]), which allows Binh Phu Wood the 3 weeks permitted by your playbook to retrieve the geolocation data [9]. 
* **Documents to Reuse:** Timber legality evidence (VNTLAS dossier) and the Formaldehyde emission test remain valid on file [10].
* **Documents to Redo or Prepare:** Plot-level geolocation (must be acquired from Binh Phu Wood), EU importer due diligence data, Proof of Origin (EVFTA), and ISPM 15 wood packaging [10].
* **Unknowns:** Whether the buyer will accept this delivery window and the exact arrival date (transit times are not in the dataset) [10].

### Option 3: Explore alternative suppliers (Lead only)
* According to your knowledge graph, **An Cuong Wood** also sources acacia from Vietnam and has clear statuses for their shipments (such as PO-2310 [15] and PO-2312 [17]).
* **Note:** This is only a lead. An Cuong Wood's capacity, pricing, lead times, and whether their existing geolocations cover your exact 18 mm acacia plywood product are unknown [11].

### Option 4: Split the shipment
* If Binh Phu Wood can provide plot-level geolocation for only a portion of the timber used in this batch, you could split the order and ship the compliant portion first, holding the rest until full documentation is secured.

---

### Trade Defence Risk Context
When deciding on these options, keep in mind that **PO-2291** carries a **medium** trade defence risk for plywood (HS 4412.33) in the EU [23]. 
* **What this means:** This level ranks within the top 5% of all trade flows scored by the risk model (representing the top 1% of high risk plus the next 4% of medium risk) [23][24].
* **Key Reasons:** 
  * The EU already has active duties on related HS 4412 products against two other countries [23].
  * There have been 6 trade cases worldwide on this product class in the last 2 years [23].
  * Existing EU duties against other countries (such as Russian birch plywood, which received a 15.8% duty in 2020 [23]) could cause trade to shift to Vietnam, increasing regulatory scrutiny [23].
* **Advice:** Ensure Binh Phu Wood maintains rigorous cost and pricing records, monitor for any EU anti-dumping petitions, and attempt to spread future orders across diversified markets.

---

### Recommendation & Next Steps
We recommend pursuing **Option 2 (Postponing the shipment)**. To execute this:
1. Contact the buyer immediately to request a ship-date extension to **2027-01-04** [10].
2. Formally request the plot-level geolocation from Binh Phu Wood, utilizing your playbook's 3-week supplier allowance [9].
3. Once received, prepare the EU importer due diligence statement, EVFTA origin proof, and ensure ISPM 15 compliant packaging is utilized [10].

The final decision is the company's.
