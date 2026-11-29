# Assistant answers

Real answers from the assistant, recorded word for word for the demo. Each run is signed in as the
example account (Binh Duong Wood Co., `exam@example.com`), on live data, with gemini-3.5-flash.
Numbers in brackets are the answer's citations; in the app each one links to its source. The
questions to ask are in [ASSISTANT_QUESTIONS.md](ASSISTANT_QUESTIONS.md).

## Options for an order with a gap (29 Nov 2026)

### PO-2291 can't get its missing documents before it ships. What are my options?

*passed in the exam (`company-fix-options`), 43.3s, 4 model calls, 8 tool calls, answered by the analyst.*

For your order **PO-2291** (valued at **USD 24,000** [19] and currently scheduled to ship to the EU on **2026-12-04** [1]), you are missing the mandatory **Plot-level geolocation** document from your supplier, Binh Phu Wood [1], which is required under the EU Deforestation Regulation (EUDR) [1]. 

If you cannot obtain these documents before the scheduled ship date, you have two primary options:

---

### Option 1: Ship Later (Postpone the shipment to the EU)
* **What it needs:** You can delay the ship date to **2027-01-04** (one month later) to allow time for the supplier to produce the documentation [16]. Your playbook allows Binh Phu Wood **3 weeks** to provide new documentation [9] (which would be by December 20, 2026, relative to today, November 29, 2026).
* **Document Status [16]:**
  * **Reuse:** Timber legality evidence (VNTLAS dossier) and Formaldehyde emission test report.
  * **Prepare:** Plot-level geolocation (once provided by the supplier), due diligence data for the EU importer, EVFTA proof of origin, and ISPM 15 wood packaging.
* **Trade Risk:** The trade defence risk for exporting HS 4412.33 plywood to the EU is **medium** [18] (Source: UN Comtrade). The EU has existing duties on related products from other countries, and there are pending US anti-dumping and anti-subsidy cases on Vietnamese hardwood plywood [18].
* **Unknowns:** Whether the buyer will accept the delayed delivery window, and the exact arrival date based on transit times [16]. 

### Option 2: Divert the Shipment to Another Market (e.g., Japan)
* **What it needs:** You can change the destination market to Japan (JP), which is one of your primary export markets [10]. 
* **Document Status [17]:**
  * **Reuse:** VNTLAS timber legality dossier.
  * **Prepare:** CPTPP or VJEPA proof of origin (replacing the EVFTA certificate) and ISPM 15 wood packaging.
  * **Dropped:** The plot-level geolocation, EU importer due diligence, and REACH formaldehyde test requirements are dropped [17].
* **Unknowns:** Any specific buyer contract terms (such as product labelling/certifications) and the exact import duty rate in Japan for HS code 4412.33 [17].

---

### Recommendation
**Option 1 (Shipping Later)** is recommended. Under your playbook, Binh Phu Wood is allowed up to 3 weeks to provide new documents [9], meaning they should be able to deliver the required geolocation details in time to support a revised ship date of **2027-01-04** [16]. This ensures full compliance with EUDR [1], avoids the risk of shipping without necessary documents, and maintains your existing EU sales contract without the need to find a new buyer or navigate unknown Japanese tariff rates and contract terms [17].

### Steps to prepare Option 1:
1. **Request a delivery window extension** from your buyer in Rotterdam to accept a revised ship date of **2027-01-04** [16].
2. **Formally request the plot-level geolocation** from Binh Phu Wood, holding them to their 3-week allowance [9].
3. **Draft the EU importer due diligence statement** as soon as the supplier provides the plot-level data [16].
4. **Prepare shipment-specific documents**, including the EVFTA proof of origin and heat-treated ISPM 15 packaging [16].
5. **Verify the validity** of your existing VNTLAS legality dossier and Formaldehyde test reports for the new shipment timeline [16].

The final decision on how to proceed is the company's.

### Do we have any solutions to alleviate this?

Asked after: *What's the status of PO-2291, and why?* (answered: PO-2291 needs action, plot geolocation missing).

*passed in the exam (`company-follow-up-options`), 54.9s, 3 model calls, 5 tool calls, answered by the analyst.*

For order **PO-2291** (valued at **24,000 USD** shipping to Rotterdam, NL [1]), the plot-level geolocation required under the EU Deforestation Regulation is currently missing from your supplier, Binh Phu Wood [1]. 

Here are your options to resolve this issue:

### Option 1: Obtain the missing documents before the ship date
* **Feasibility:** Not feasible. The order is scheduled to ship on **2026-12-04** (just 5 days from today) [1]. Your playbook policy allows Binh Phu Wood **3 weeks** to provide new documentation [6], which would not give them enough time before the vessel departs.

### Option 2: Delay the shipment (Recommended)
You can postpone the ship date to **2026-12-20** (3 weeks from today) to allow your supplier sufficient time [6][7].
* **Documents to Reuse:** Timber legality evidence (VNTLAS dossier) and the Formaldehyde emission test [7].
* **Documents to Prepare:** Plot-level geolocation (from the supplier), due diligence data for the EU importer, proof of origin (EVFTA certificate), and ISPM 15 wood packaging [7].
* **Trade Risk:** **Medium** (ranked in the top 5% of trade flows) [9]. The EU already has active duties on related products (HS 4412) against other countries, and there have been 6 global cases on this product category in the last two years [9]. 
* **Unknowns:** Buyer delivery window acceptance, final arrival date, and associated freight/delay costs [7].

### Option 3: Redirect the shipment to the United States
You can change the destination market to the US, which removes the EU deforestation requirements [8].
* **Documents Dropped:** Plot-level geolocation, EU importer due diligence, and proof of origin [8].
* **Documents to Reuse/Prepare:** You would reuse your timber legality evidence and species declaration [8]. However, you must prepare **new** documents: a Lacey Act declaration, a core-veneer origin certification, and a TSCA Title VI formaldehyde emission test (to replace the EU-standard EN 717-1 test) [8].
* **Trade Risk:** **High friction.** The US Department of Commerce and ITC issued findings of dumping and subsidies on hardwood plywood from Vietnam in mid-2026, meaning anti-dumping and countervailing duties will likely apply [8].
* **Unknowns:** US import duties, buyer contract terms, and freight changes [8].

---

### Recommendation
**Option 2 (Delaying the shipment to 2026-12-20)** is strongly recommended. Redirecting to the US (Option 3) avoids the deforestation rule but exposes the shipment to complex new US filing requirements (Lacey Act, TSCA Title VI compliance) and potentially heavy anti-dumping and countervailing duties [8]. Delaying the EU shipment gives your supplier the 3 weeks they are allowed [6] to gather the correct geolocation data, preserving your primary market sale.

### Next Steps to Prepare Option 2:
1. **Contact the buyer** to confirm they will accept the new delivery window (as the buyer's accepted window is currently unknown) [7].
2. **Formally request the plot-level geolocation data** from Binh Phu Wood [1][6].
3. **Draft the EU importer due diligence data** and prepare the EVFTA proof of origin and ISPM 15 wood packaging [7].
4. **Re-evaluate the on-file VNTLAS dossier and formaldehyde test reports** to ensure their validity covers the new shipment window [7].

*The final decision on how to proceed rests with your company.*
