# Questions to ask the assistant

These are the questions the assistant's exams ask (`ai/server/eval/exam.js` for a signed-in
company, `ai/server/eval/golden.js` for the browser demo), grouped by what they're for, each with a
sample answer.

Order and supplier names below are the demo company's (Binh Duong Wood Co., sign in as in the
[README](../README.md)); PO-2291 is its acacia plywood order to Rotterdam from Binh Phu Wood, which is
missing documents. With your own company, use your own order IDs and suppliers.

The sample answers are real answers from the deployed assistant on 3 December 2026: company
questions signed in as the example account, browser-demo questions signed out. Numbers in brackets
are citations; in the app each one links to its source. Orders, news and scores change, so the same
question on another day gets a different answer.

## Orders

- How many open orders do I have?

  <details><summary>Sample answer</summary>

  You currently have **13** open orders [1].

  </details>

- Which of my open orders are in the clear?

  <details><summary>Sample answer</summary>

  Based on your current orders list [1], there are **10 open orders** that are currently in the clear:

  *   **PO-2310**: Rubberwood panels · 20 mm to Singapore (SG), shipping on 2026-12-10 ($12,000 USD) [5]
  *   **PO-2311**: Birch plywood · 12 mm to Osaka (JP), shipping on 2026-12-11 ($13,500 USD) [6]
  *   **PO-2312**: Rubberwood panels · 20 mm to Antwerp (BE), shipping on 2026-12-12 ($15,000 USD) [7]
  *   **PO-2313**: Birch plywood · 12 mm to Singapore (SG), shipping on 2026-12-13 ($16,500 USD) [8]
  *   **PO-2314**: Rubberwood panels · 20 mm to Busan (KR), shipping on 2026-12-14 ($18,000 USD) [9]
  *   **PO-2315**: Birch plywood · 12 mm to Rotterdam (NL), shipping on 2026-12-15 ($19,500 USD) [10]
  *   **PO-2316**: Rubberwood panels · 20 mm to Tokyo (JP), shipping on 2026-12-16 ($21,000 USD) [11]
  *   **PO-2317**: Birch plywood · 12 mm to Singapore (SG), shipping on 2026-12-17 ($22,500 USD) [12]
  *   **PO-2318**: Rubberwood panels · 20 mm to Hamburg (DE), shipping on 2026-12-18 ($24,000 USD) [13]
  *   **PO-2319**: Birch plywood · 12 mm to Osaka (JP), shipping on 2026-12-19 ($25,500 USD) [14]

  </details>

- What's the status of PO-2291, and why?

  <details><summary>Sample answer</summary>

  The status of order **PO-2291** is **Action needed** (exposed) [2]. 

  This is due to **1 missing compliance document (gap)** [2]:
  * **Plot-level geolocation**: The plot-level geolocation is **missing** and not on file from the supplier, Binh Phu Wood. This is required under **Article 9(1)(d) of the EU Deforestation Regulation (EU) 2023/1115** [3], which requires the geolocation of all plots of land where the timber was produced [3].

  ### Other Checklist Items Status:
  * **On File**:
    * **Timber legality evidence**: The VNTLAS legality dossier is on file under the EU Deforestation Regulation [3].
    * **Formaldehyde emission test**: A test report from March 2026 is on file under the REACH formaldehyde restriction, Regulation (EU) 2023/1464 [4].
  * **To Prepare**:
    * **Due diligence data for the EU importer**: Lot data with geolocation and legality references need to be prepared under the EU Deforestation Regulation [3].
    * **Proof of origin**: EVFTA certificate of origin or origin declaration needs to be prepared under the EU–Vietnam Free Trade Agreement (EVFTA) [5].
    * **ISPM 15 wood packaging**: Heat-treated, marked pallets and crates need to be prepared under international trade phytosanitary standards (ISPM 15) [6].

  </details>

- Which of my orders ships next, and is it ready to go?

  <details><summary>Sample answer</summary>

  Your next shipping order is **PO-2291**, which is scheduled to ship tomorrow on **2026-12-04** [2]. 

  It is **not** ready to go. Its status is currently **Action needed** [2]. 

  **Details on why it is not ready:**
  * **Order Value:** $24,000 USD [2]
  * **Product:** Acacia plywood · 18 mm [2]
  * **Supplier:** Binh Phu Wood [2]
  * **Missing Requirement:** The checklist has a gap for **Plot-level geolocation** [2], which is required under the EU Deforestation Regulation (EU) 2023/1115 [3]. The note indicates this is not on file from Binh Phu Wood [2].

  </details>

- Who supplies PO-2291?

  <details><summary>Sample answer</summary>

  PO-2291 is supplied by **Binh Phu Wood** [1][2].

  </details>

- What HS code is on PO-2291?

  <details><summary>Sample answer</summary>

  Order PO-2291 has the HS code **4412.33** [2].

  </details>

- What's my largest open order by value?

  <details><summary>Sample answer</summary>

  Your largest open order by value is **PO-2320** with a value of **54,300 USD** [1]. 

  Here are the details of this order [15]:
  * **Product:** Kitchen cabinet set
  * **Supplier:** Binh Phu Wood
  * **Destination:** Long Beach, US (Market: US)
  * **Ship Date:** 2026-12-19
  * **Status:** Action needed (exposed)
  * **Outstanding Gaps:** 
    * **Formaldehyde emission test (mismatch):** The document currently on file is EN 717-1, but the US market expects TSCA Title VI certification under 40 CFR part 770 [16].

  </details>

- Which markets do my open orders go to, and how many to each?

  <details><summary>Sample answer</summary>

  Your open orders go to the following markets [1]:

  * **European Union (EU)**: 5 orders (PO-2291, PO-2304, PO-2312, PO-2315, PO-2318)
  * **Singapore (SG)**: 3 orders (PO-2310, PO-2313, PO-2317)
  * **Japan (JP)**: 3 orders (PO-2311, PO-2316, PO-2319)
  * **South Korea (KR)**: 1 order (PO-2314)
  * **United States (US)**: 1 order (PO-2320)

  </details>

- Compare my EU and US orders: how many open orders and what total value in each market?

  <details><summary>Sample answer</summary>

  Based on your current order data, here is the comparison between your European Union and United States markets:

  ### **European Union (EU)**
  * **Open Orders:** 5 orders [1]
  * **Total Value:** $100,500 USD [1]
  * **Individual Orders:**
    * **PO-2291:** $24,000 USD (Acacia plywood, shipping to Rotterdam, NL) [2]
    * **PO-2304:** $18,000 USD (Acacia plywood, shipping to Hamburg, DE) [4]
    * **PO-2312:** $15,000 USD (Rubberwood panels, shipping to Antwerp, BE) [5]
    * **PO-2315:** $19,500 USD (Birch plywood, shipping to Rotterdam, NL) [6]
    * **PO-2318:** $24,000 USD (Rubberwood panels, shipping to Hamburg, DE) [7]

  ### **United States (US)**
  * **Open Orders:** 1 order [8]
  * **Total Value:** $54,300 USD [8]
  * **Individual Orders:**
    * **PO-2320:** $54,300 USD (Kitchen cabinet set, shipping to Long Beach, US) [9]

  </details>

## Missing documents and compliance

- Which of my open orders ship to the EU, and which of them are missing documents?

  <details><summary>Sample answer</summary>

  Based on your current workspace, you have **5 open orders** shipping to the EU [1]:

  ### Orders with Missing Documents (Action Needed)
  *   **PO-2291** (Value: $24,000 USD, shipping to Rotterdam, NL on 2026-12-04) [2]:
      *   **Status**: Action needed [2].
      *   **Missing Document**: **Plot-level geolocation** (Not on file from Binh Phu Wood) [2]. This is required under Article 9(1)(d) of the EU Deforestation Regulation (EU) 2023/1115 [3].
  *   **PO-2304** (Value: $18,000 USD, shipping to Hamburg, DE on 2026-12-07) [4]:
      *   **Status**: Action needed [4].
      *   **Missing Document**: **Plot-level geolocation** (Not on file from Binh Phu Wood) [4]. This is required under Article 9(1)(d) of the EU Deforestation Regulation (EU) 2023/1115 [3].

  ### Orders In the Clear (No Gaps)
  *   **PO-2312** (Value: $15,000 USD, shipping to Antwerp, BE on 2026-12-12) [5]: In the clear [5].
  *   **PO-2315** (Value: $19,500 USD, shipping to Rotterdam, NL on 2026-12-15) [6]: In the clear [6].
  *   **PO-2318** (Value: $24,000 USD, shipping to Hamburg, DE on 2026-12-18) [7]: In the clear [7].

  </details>

- Which of my orders could be held at the EU border, and why?

  <details><summary>Sample answer</summary>

  Two of your orders destined for the EU could be held at the border due to unresolved compliance gaps:

  1. **PO-2291** (Acacia plywood · 18 mm, USD 24,000, shipping on 2026-12-04) [2]
  2. **PO-2304** (Acacia plywood · 12 mm, USD 18,000, shipping on 2026-12-07) [4]

  ### Why they could be held:
  * **Missing Plot-level Geolocation:** Both orders are marked as **Action needed** because they lack required plot-level geolocation data from the supplier, Binh Phu Wood [2][4]. 
  * **Regulatory Requirement:** This information is strictly required under **Article 9(1)(d) of the EU Deforestation Regulation (EU) 2023/1115 (EUDR)**, which demands geolocation records for all plots of land where the timber was produced [3]. Shipping without this information risks customs holds or non-compliance penalties at the EU port of entry.

  </details>

- Which of my suppliers have no plot geolocation on file for my EU orders?

  <details><summary>Sample answer</summary>

  Based on your EU orders, **Binh Phu Wood** is the only supplier that does not have plot geolocation on file [1]. 

  This affects the following orders:
  * **PO-2291** (Acacia plywood · 18 mm) – Plot-level geolocation is missing [2], which is required under the EU Deforestation Regulation (EUDR) (Regulation (EU) 2023/1115) [3].
  * **PO-2304** (Acacia plywood · 12 mm) – Plot-level geolocation is also missing for this shipment [7], with the same requirement outstanding [3].

  In contrast, your other EU suppliers—**An Cuong Wood** (orders PO-2312 and PO-2318) [8][10] and **Mekong Timber** (order PO-2315) [9]—both have their plot-level geolocations successfully on file.

  </details>

- Which documents is Binh Phu Wood missing for my orders?

  <details><summary>Sample answer</summary>

  Based on your open orders with **Binh Phu Wood**, the supplier is missing or has incorrect documentation for the following items:

  ### 1. Plot-level Geolocation (Missing)
  * **Affected Orders:** **PO-2291** [2] and **PO-2304** [7] (destined for the EU)
  * **Details:** This document is completely missing [2][7]. It is required under the **EU Deforestation Regulation (EU) 2023/1115 (Article 9(1)(d))** to trace the exact plots of land where the timber was harvested [3].

  ### 2. Formaldehyde Emission Test (Document Mismatch)
  * **Affected Order:** **PO-2320** [8] (destined for the US)
  * **Details:** The current document on file is **EN 717-1** (the European standard) [8], but the US customs authority requires a **TSCA Title VI** certified formaldehyde emission test under **40 CFR part 770** [10]. Binh Phu Wood must provide the TSCA Title VI compliant certification [8][10].

  </details>

- Which documents do I already have on file for PO-2291?

  <details><summary>Sample answer</summary>

  For order **PO-2291** [2], you currently have the following documents already on file:

  *   **Timber legality evidence** (VNTLAS legality dossier) [3]
  *   **Formaldehyde emission test** (Test report, March 2026) [4]

  </details>

- Which orders ship in the next 14 days and still have missing documents? What should I do first?

  <details><summary>Sample answer</summary>

  ### Orders Shipping in the Next 14 Days with Missing Documents

  There are two orders shipping in the next 14 days that have missing documents. Their combined order value is **$42,000 USD** [38]:

  1. **PO-2291** [2]:
     * **Ship Date:** 2026-12-04 (Tomorrow) [2]
     * **Value:** $24,000 USD [2]
     * **Product:** Acacia plywood · 18 mm [2] (Stock SKU: G-6106D5 [36])
     * **Status:** Action needed [2] (Missing **Plot-level geolocation** [2])
     * **Connection Path:** Binh Phu Wood buys acacia from Vietnam; Logs (wood in the rough) (HS 4403) → Veneer sheets (HS 4408) → Plywood and veneered panels (HS 4412) [15].

  2. **PO-2304** [4]:
     * **Ship Date:** 2026-12-07 [4]
     * **Value:** $18,000 USD [4]
     * **Product:** Acacia plywood · 12 mm [4] (Stock SKU: G-058879 [35])
     * **Status:** Action needed [4] (Missing **Plot-level geolocation** [4])
     * **Connection Path:** Binh Phu Wood buys acacia from Vietnam; Logs (wood in the rough) (HS 4403) → Veneer sheets (HS 4408) → Plywood and veneered panels (HS 4412) [17].

  All other orders scheduled to ship in the next 14 days are currently in the clear [1].

  ---

  ### What You Should Do First (Options & Recommendation)

  Since **PO-2291** ships tomorrow [2], you must address it immediately. Here are your options:

  #### Option 1: Get the missing documents before the ship date
  The playbook allows Binh Phu Wood 3 weeks to provide new documentation [10]. Because the order ships tomorrow [2], this allowance does not fit the current schedule.

  #### Option 2: Agree on a later ship date with the buyer
  Comparing a new ship date of **2026-12-24** (3 weeks later, matching your playbook allowance) [10][13]:
  * **Documents to Reuse:** VNTLAS legality dossier (Timber legality evidence) and Formaldehyde emission test [13].
  * **Documents to Redo/Prepare:** Plot-level geolocation, Lot data with geolocation and legality references (Due diligence data), EVFTA certificate of origin or origin declaration (Proof of origin), and heat-treated marked pallets/crates (ISPM 15 wood packaging) [13].
  * **Unknowns:** The buyer delivery window and transit/arrival dates are unknown [13]. Freight and the cost of a delay are also unknown.

  #### Option 3: Check another supplier (Lead only)
  An Cuong Wood is connected to acacia through its sourcing path: An Cuong Wood buys acacia from Vietnam; Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) → Builders' joinery and assembled flooring (HS 4418) [20]. They supply EU-destined rubberwood panels [34], and their EU order PO-2312 is "In the clear" [7]. This suggests they may have robust compliance frameworks, though their capacity, price, lead time, and whether their documentation covers this specific plywood product are unknown.

  #### Option 4: Split the shipment
  If a portion of the acacia plywood has the necessary plot-level geolocation, you could split the order and ship only the compliant portion.

  ---

  ### Trade Defense Risk Context
  For HS 4412.33 (PO-2291), the trade defense risk level is **Medium** [26] (ranking in the next 4% of trade flows). 
  * **Reasons:** The EU has duties in force on related products (HS 4412) against 2 other countries and on this HS code against 1 other country, creating potential trade diversion to Vietnam [26]. There are also 6 worldwide cases on this code in the last 2 years [26].
  * **Past Cases:** EU Russian Birch Plywood in 2020 (15.8% duty imposed) and US Hardwood/Decorative Plywood from Vietnam in 2025 (both cases pending) [26].
  * **Advice:** Keep detailed cost/pricing records, monitor potential anti-dumping petitions, and diversify market destinations (*Source: UN Comtrade* [26]).

  ---

  ### Recommendation & Next Steps
  **Recommendation:** **Option 2 (Agree on a later ship date of 2026-12-24)** [13] is the most viable path. Tomorrow's shipment cannot be made compliant in time, and your playbook allows Binh Phu Wood 3 weeks to compile the missing plot-level geolocation [10].

  **Action Plan:**
  1. **Contact the buyer immediately** to request a delivery window extension and confirm if they can accept the delay [13].
  2. **Formally request the plot-level geolocation** from Binh Phu Wood under the 3-week playbook allowance [10].
  3. **Prepare the remaining paperwork** (EVFTA certificate of origin, due diligence data, and ISPM 15 packaging check) [13].

  Ultimately, the decision is the company's.

  </details>

- Are any rules changing soon in the markets I ship to?

  <details><summary>Sample answer</summary>

  There is one rule changing within the next year in the markets you ship to [1]:

  *   **Market:** United States (US) [1]
  *   **Effective Date:** 2027-01-01 [1]
  *   **Change:** Under the **US Section 232 duties on timber, lumber and derivative products** (Proclamation 10976), certain upholstered wooden products as well as kitchen cabinets and vanities will see tariff category adjustments, including a 25% rate and a later increase taking effect on January 1, 2027 [1]. You should recheck the rate in force on any shipment landing on or after this date [1].
  *   **Affected Orders:** There are currently no open orders to this market shipping on or after this date that are affected [1].

  *The decision on how to proceed remains the company's.*

  </details>

## Suppliers and risk

- What does Binh Phu Wood buy, and from where?

  <details><summary>Sample answer</summary>

  Based on the company's knowledge graph, **Binh Phu Wood** buys **acacia** from **Vietnam** [14]. 

  Specifically, they purchase this material in the following form:
  * **Logs (wood in the rough) (HS 4403)** [14].

  These logs are then processed through their supply chain (such as into veneer sheets or sawn wood) to manufacture products like acacia plywood [14] and wooden kitchen cabinets [23].

  </details>

- Which supplier has the most open orders, and how many?

  <details><summary>Sample answer</summary>

  **An Cuong Wood** and **Mekong Timber** are tied for having the most open orders, with **5 open orders** each [1].

  The breakdown of open orders by supplier is as follows:

  *   **An Cuong Wood (5 orders):** PO-2310 [5], PO-2312 [7], PO-2314 [9], PO-2316 [11], and PO-2318 [13].
  *   **Mekong Timber (5 orders):** PO-2311 [6], PO-2313 [8], PO-2315 [10], PO-2317 [12], and PO-2319 [14].
  *   **Binh Phu Wood (3 orders):** PO-2291 [2], PO-2304 [4], and PO-2320 [15].

  In total, there are 13 active open orders [17].

  </details>

- If Binh Phu Wood can't send the missing documents before shipping, which orders and how much value
  are at risk?

  <details><summary>Sample answer</summary>

  If Binh Phu Wood is unable to supply the missing compliance documentation before shipping, there are **3 orders** with a combined total value of **96,300 USD** at risk [1][8]:

  ### 1. EUDR Geolocation Documents (2 Orders at Risk)
  These orders are missing the **Plot-level geolocation** required under the EU Deforestation Regulation (EUDR) [1][3]:
  * **PO-2291** (Acacia plywood · 18 mm) shipping to Rotterdam, NL on 2026-12-04: **24,000 USD** [1]
  * **PO-2304** (Acacia plywood · 12 mm) shipping to Hamburg, DE on 2026-12-07: **18,000 USD** [1]
  * **Subtotal Value at Risk:** **42,000 USD** [7]

  ### 2. US Formaldehyde Standard Documents (1 Order at Risk)
  This order has a documentation mismatch because the US market requires TSCA Title VI certification, but only the European EN 717-1 standard is on file from Binh Phu Wood [1][6]:
  * **PO-2320** (Kitchen cabinet set) shipping to Long Beach, US on 2026-12-19: **54,300 USD** [1]

  All three shipments are currently marked as "Action needed" [1].

  </details>

## Connections (knowledge graph)

- What if Vietnam restricts acacia log exports?

  <details><summary>Sample answer</summary>

  An export restriction by Vietnam on acacia logs would affect **8 open orders** [1] with a total value of **$186,300 USD** [13][24]:

  ### Binh Phu Wood Supply Chain
  Binh Phu Wood supplies 3 affected orders using Vietnamese acacia logs [1]:
  *   **PO-2291** ($24,000 USD [13]): Acacia plywood · 18 mm bound for Rotterdam, NL [2]. 
      *   *Path:* Logs (wood in the rough) (HS 4403) → Veneer sheets (HS 4408) [3] → Plywood and veneered panels (HS 4412) [3][2].
  *   **PO-2304** ($18,000 USD [13]): Acacia plywood · 12 mm bound for Hamburg, DE [4]. 
      *   *Path:* Logs (wood in the rough) (HS 4403) → Veneer sheets (HS 4408) [3] → Plywood and veneered panels (HS 4412) [3][4].
  *   **PO-2320** ($54,300 USD [13]): Kitchen cabinet set bound for Long Beach, US [11]. 
      *   *Path:* Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Wooden furniture (HS 9403.30, 9403.40) [12][11].

  ### An Cuong Wood Supply Chain
  An Cuong Wood supplies 5 affected orders using Vietnamese acacia logs, all following the same material chain [1]:
  *   *Path:* Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Builders' joinery and assembled flooring (HS 4418) [6].
  *   **PO-2310** ($12,000 USD [13]): Rubberwood panels · 20 mm bound for Singapore, SG [5].
  *   **PO-2312** ($15,000 USD [13]): Rubberwood panels · 20 mm bound for Antwerp, BE [7].
  *   **PO-2314** ($18,000 USD [13]): Rubberwood panels · 20 mm bound for Busan, KR [8].
  *   **PO-2316** ($21,000 USD [13]): Rubberwood panels · 20 mm bound for Tokyo, JP [9].
  *   **PO-2318** ($24,000 USD [13]): Rubberwood panels · 20 mm bound for Hamburg, DE [10].

  </details>

- If Vietnam restricted acacia log exports, which of my orders would be hit?

  <details><summary>Sample answer</summary>

  If Vietnam restricted acacia log exports, **8 of your orders** would be hit [1]. These orders are connected to Vietnamese acacia logs through your suppliers' sourcing and material chains as follows:

  *   **PO-2291** (Acacia plywood · 18 mm) is connected because supplier Binh Phu Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Veneer sheets (HS 4408) [3] → Plywood and veneered panels (HS 4412) [3][2].
  *   **PO-2304** (Acacia plywood · 12 mm) is connected because supplier Binh Phu Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Veneer sheets (HS 4408) [3] → Plywood and veneered panels (HS 4412) [3][4].
  *   **PO-2310** (Rubberwood panels · 20 mm) is connected because supplier An Cuong Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Builders' joinery and assembled flooring (HS 4418) [6][5].
  *   **PO-2312** (Rubberwood panels · 20 mm) is connected because supplier An Cuong Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Builders' joinery and assembled flooring (HS 4418) [6][7].
  *   **PO-2314** (Rubberwood panels · 20 mm) is connected because supplier An Cuong Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Builders' joinery and assembled flooring (HS 4418) [6][8].
  *   **PO-2316** (Rubberwood panels · 20 mm) is connected because supplier An Cuong Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Builders' joinery and assembled flooring (HS 4418) [6][9].
  *   **PO-2318** (Rubberwood panels · 20 mm) is connected because supplier An Cuong Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Builders' joinery and assembled flooring (HS 4418) [6][10].
  *   **PO-2320** (Kitchen cabinet set) is connected because supplier Binh Phu Wood buys acacia logs from Vietnam: Logs (wood in the rough) (HS 4403) → Sawn wood (lumber) (HS 4407) [3] → Wooden furniture (HS 9403.30, 9403.40) [12][11].

  </details>

- Why is PO-2291 linked to acacia?

  <details><summary>Sample answer</summary>

  **PO-2291** (Acacia plywood · 18 mm) is linked to acacia through the sourcing practices of its supplier, **Binh Phu Wood**, and the manufacturing steps of the wood material chain [2]:

  1. **Supplier Sourcing**: Binh Phu Wood buys Vietnamese **acacia** logs, as verified by their species document [2].
  2. **Material Chain Steps**:
     * **Logs (HS 4403)** are processed into **Veneer sheets (HS 4408)** (via peeling or slicing) [2, 3].
     * **Veneer sheets** are then bonded together to manufacture the final product, **Plywood and veneered panels (HS 4412)** [2, 3], which is the exact product supplied for PO-2291 [2].

  </details>

## What if

- What if PO-2291 went to Japan instead?

  <details><summary>Sample answer</summary>

  If order PO-2291 (valued at 24,000 USD [2]) were shipped to Japan instead of the EU, it would change the compliance and documentation requirements as follows [1]:

  ### Documents to Reuse
  * **Timber legality evidence:** You can reuse the VNTLAS legality dossier (also required for the EU), though its validity and shipment scope will still need to be reviewed [1].

  ### Documents to Prepare or Redo
  * **Proof of origin (Changes):** You must re-issue the proof of origin. The EVFTA certificate of origin or origin declaration must be changed to CPTPP or VJEPA proof of origin [1]. This is critical as your playbook policy states you must never ship an order without its required certificate of origin [6].
  * **ISPM 15 wood packaging (Prepare):** This is the same requirement as the EU, but shipment-specific evidence still needs to be prepared and checked for this order [1].

  ### Requirements Dropped (Unnecessary)
  Shipping to Japan would eliminate the EU-specific requirements that are currently causing compliance gaps [1]:
  * Plot-level geolocation (which is currently missing and has flagged the order as "Action needed") [1, 2]
  * Due diligence data for the EU importer [1]
  * Formaldehyde emission test [1]

  ### Unknowns (What the data cannot answer)
  * **Buyer and contract terms:** Any specific certifications, labelling, or testing required by a Japanese buyer are not in the system [1].
  * **Import duty:** This depends on the specific Japanese tariff line for HS 4412.33 and the origin preference (CPTPP or VJEPA) used [1].
  * **Freight and logistics:** Any changes to freight rates or transportation costs are unknown.

  *The decision to redirect this shipment ultimately rests with the company.*

  </details>

- What if PO-2291 shipped a month later?

  <details><summary>Sample answer</summary>

  If **PO-2291** (valued at 24,000 USD [1]) ships a month later on **2027-01-04** instead of 2026-12-04 [4], the paperwork requirements would be impacted as follows:

  ### Documents to Reuse
  You can reuse the following documents already on file, though their validity and shipment scope still need to be reviewed [4]:
  *   **Timber legality evidence**: VNTLAS legality dossier [4].
  *   **Formaldehyde emission test**: Test report from March 2026 [4].

  ### Requirements to Reevaluate or Prepare
  You will still need to address or prepare these items for the new ship date [4]:
  *   **Plot-level geolocation**: Still missing/not on file from Binh Phu Wood [4].
  *   **Due diligence data for the EU importer** (Tag: Prepare) [4].
  *   **Proof of origin** (Tag: Prepare) [4].
  *   **ISPM 15 wood packaging** (Tag: Prepare) [4].

  ### Unknown Factors
  The system cannot verify:
  *   **Buyer delivery window**: Whether the buyer will accept this contract date [4].
  *   **Arrival date**: Transit time and estimated arrival cannot be calculated [4].

  There are **no dropped requirements** associated with this change [4].

  ### Playbook Rules Applied
  *   **Supplier Allowance**: Your playbook allows Binh Phu Wood 3 weeks to provide new documentation [7]. Shifting the ship date to 2027-01-04 provides 32 days (approximately 4.57 weeks [8]) from today (2026-12-03), which fits within this 3-week allowance to obtain the missing plot-level geolocation [1][4][7].
  *   **Policy Rule**: Under your policy, you must never ship an order without its required certificate of origin [6]. The "Proof of origin" (EVFTA certificate of origin or origin declaration) is currently flagged to Prepare and must be completed before shipping [4].
  *   **Margin Threshold**: The rule flagging any order where the projected margin drops below 8% cannot be verified because margin and cost data are not available in the system [5].

  </details>

- PO-2291 can't get its missing documents before it ships. What are my options? (it compares
  getting the documents in time, shipping later and another supplier, and recommends one)

  <details><summary>Sample answer</summary>

  For **PO-2291** (SKU: G-6106D5, value: 24,000 USD, shipping to Rotterdam, NL) [2][53], the order is currently flagged because the **Plot-level geolocation** document required by the EU Deforestation Regulation (EUDR) is missing from supplier Binh Phu Wood [2][3]. 

  The knowledge graph shows that **PO-2291** is connected to the acacia material chain because Binh Phu Wood buys acacia logs from Vietnam to produce veneer sheets, which are then bonded into the final 18 mm acacia plywood [12]. Since the shipment is scheduled for tomorrow (2026-12-04) [2], here are your options:

  ### Option 1: Obtain the missing documents before shipping
  Your playbook allows Binh Phu Wood 3 weeks to provide new documentation [9]. Since the shipment is scheduled for tomorrow [2], it is impossible to obtain these documents before the ship date under this timeline. 

  ### Option 2: Delay shipment (Recommended)
  You can renegotiate the shipment date with your buyer to a later date, such as **2027-01-04** [10], allowing Binh Phu Wood enough time to provide the missing paperwork.
  * **Documents to reuse:** Timber legality evidence and Formaldehyde emission test [10].
  * **Documents to reevaluate/prepare:** Plot-level geolocation, Due diligence data for the EU importer, Proof of origin, and ISPM 15 wood packaging [10].
  * **Unknowns:** The buyer's delivery window acceptance and the actual arrival date (transit time) [10]. Costs of delay and freight are also unknown.

  ### Option 3: Investigate an alternative supplier (Lead to check)
  As a lead to check rather than a concrete plan, **An Cuong Wood** is connected to your acacia material chain (purchasing acacia logs from Vietnam) [18] and has the required plot-level geolocation on file for other orders, specifically **PO-2312** (SKU: G-5C0DD7) [36][51]. However, An Cuong Wood's capacity, pricing, lead time, and whether their existing documentation covers this specific product are currently unknown.

  ### Option 4: Split the shipment
  If a portion of the acacia plywood order can be verified with compliant plot-level geolocation records from Binh Phu Wood, you could split the shipment and send the compliant portion first.

  ---

  ### Recommendation & Next Steps
  We recommend **Option 2 (Delaying the shipment)**, as it ensures compliance with EU regulations while working within your supplier's playbook timeline. 

  To execute this option, follow these steps in order:
  1. **Contact the buyer** in Rotterdam to negotiate shifting the ship date to January 4, 2027, and confirm their delivery window [10].
  2. **Instruct Binh Phu Wood** to compile and submit the missing Plot-level geolocation records, utilizing their 3-week playbook allowance [9].
  3. **Prepare remaining shipment-level paperwork**, including the Due diligence data for the EU importer, EVFTA proof of origin, and ISPM 15 packaging checks [10].
  4. **Re-verify** the validity of the existing Timber legality evidence and Formaldehyde emission test before the new departure date [10].

  *Please note: The final decision on how to proceed rests entirely with your company.*

  </details>

## Trade risk

- How likely is the US to open a trade defence case on PO-2320's cabinets?

  <details><summary>Sample answer</summary>

  The trade defence risk of the US opening an anti-dumping or anti-subsidy case on PO-2320's kitchen cabinets (HS 9403.40) is rated as **medium** [4]. This rating means the trade flow ranks within the next 4% of all trade flows ranked by the model; it is a ranking among historical risks rather than a specific probability of a case being opened [4].

  ### Key Risk Factors
  * **Large Supply Volume:** Vietnam is already a large supplier of these cabinets to the US market [4].
  * **Active Enforcement:** The US has opened 25 trade defence cases against Vietnam over the last 5 years [4].
  * **Existing Measures:** The US has active duties in force on related products (within HS 9403) against 4 other countries [4].

  The trade figures used for this model are from September 2025 to August 2026 (Source: UN Comtrade) [4]. Because these Comtrade figures are a year or more old, they may not fully capture the latest market shifts and should be verified against recent customs records.

  ### Closest Past Cases
  * **Wooden Cabinets and Vanities (China, 2019):** An anti-subsidy case resulted in a **20.93%** duty, while a parallel anti-dumping case resulted in a **251.64%** duty [4].
  * **Boltless Steel Shelving Units Prepackaged for Sale (Thailand, 2023):** An anti-dumping case resulted in a **2.75%** duty being imposed [4].

  ### Practical Advice
  To manage this risk, it is recommended to:
  1. **Spread orders across different markets** to avoid over-exposure to US trade policy changes.
  2. **Keep meticulous cost and pricing records ready** in the event that US authorities launch an investigation, as exporters must quickly prove they are not dumping.
  3. **Actively watch for petitions** filed by US domestic cabinet producers.

  *(Source: UN Comtrade)* [4]

  </details>

- Would the US be riskier than Rotterdam for my acacia plywood (PO-2291)?

  <details><summary>Sample answer</summary>

  Yes, **the US would be riskier** than Rotterdam (EU) for your acacia plywood (PO-2291, HS 4412.33). 

  Here is the comparison between the two destinations:

  ### 1. United States — **High Risk**
  The trade defence risk for shipping acacia plywood to the US is rated as **high** [5] (ranking in the top 1% of trade flows). 
  * **Key Reasons:** 
    * The US opened trade defence cases against Vietnam on this product last year [5].
    * The US has launched 25 trade defence cases against Vietnam over the last 5 years [5].
    * Vietnam is already a large supplier of this product to the US market [5].
  * **Active/Pending Cases:** 
    * In 2025, the US initiated both **anti-dumping** and **anti-subsidy** cases against Vietnam for *Hardwood and Decorative Plywood*, both of which are currently pending [5].

  ### 2. Rotterdam (EU) — **Medium Risk**
  Your current order PO-2291 shipping to Rotterdam carries a **medium** trade defence risk [4] (ranking in the next 4% of trade flows).
  * **Key Reasons:** 
    * The EU has active duties in force on related products (HS 4412) against two other countries, and on HS 4412.33 itself against one other country, raising the risk that trade might shift to Vietnam and trigger defensive measures [4].
    * There have been 6 cases opened on this product category globally in the last 2 years [4].
  * **Past Cases:** 
    * A similar EU case against Russian *Birch Plywood* in 2020 resulted in a **15.8%** anti-dumping duty being imposed [4].

  ### Practical Advice
  If you decide to shift or split shipments, keep in mind that US enforcement on Vietnamese plywood is highly active, with key cases currently pending. You should continue to monitor these US cases closely while preparing to provide detailed cost structures if necessary.

  *(Source: UN Comtrade, Trade Risk Assessment)*

  </details>

## Playbook

- How many playbook rules do I have switched on, and what are they?

  <details><summary>Sample answer</summary>

  You have **3** playbook rules switched on [1]:

  1. **Threshold Rule:** Flag any order where the projected margin drops below 8% [1].
  2. **Policy Rule:** Never ship an order without its required certificate of origin [1].
  3. **Supplier Rule:** Allow Binh Phu Wood 3 weeks to provide any new documentation [1].

  </details>

- Which of my playbook rules apply to PO-2291?

  <details><summary>Sample answer</summary>

  Two of your three playbook rules apply directly to order **PO-2291**, while one cannot be checked with the available data:

  ### 1. Policy Rule: Required Certificate of Origin [5]
  * **Rule**: "Never ship an order without its required certificate of origin." [5]
  * **Application**: Order PO-2291 requires **Proof of origin** (EVFTA certificate of origin or origin declaration) [8]. Its status is currently **prepare** (meaning it is yet to be completed) [2]. Since the order is scheduled to ship tomorrow on **2026-12-04** [2], this policy prohibits shipment unless this document is finalized and on file before departure.

  ### 2. Supplier Rule: Document Grace Period [6]
  * **Rule**: "Allow Binh Phu Wood 3 weeks to provide any new documentation." [6]
  * **Application**: The supplier for PO-2291 is **Binh Phu Wood** [2], and the order has an active gap because **Plot-level geolocation** is missing from them [2]. Under this rule, they are allowed a 3-week window to provide it [6]. However, because the shipment is due tomorrow [2], this grace period conflicts with the imminent departure, meaning you will either need to delay the shipment or expedite the collection of this document.

  ### 3. Threshold Rule: Minimum Projected Margin (Cannot be Checked) [4]
  * **Rule**: "Flag any order where the projected margin drops below 8%." [4]
  * **Application**: Since projected margin data for PO-2291 is not available within the system, this rule cannot currently be evaluated.

  </details>

## News watch

- Is there any recent news that affects my materials?

  <details><summary>Sample answer</summary>

  Based on your company profile [1] and recent trade alerts, several recent news developments directly impact your primary materials: **plantation acacia, rubberwood, and imported veneers (such as birch and okoume)**.

  ### 1. EU Deforestation Regulation (EUDR) Deadline Approaching (High Risk)
  * **Affected Materials:** Plantation acacia, rubberwood, and imported veneers (birch/okoume) used in EU-bound plywood and panels [1][3].
  * **The News:** 
    * On **December 2, 2026**, DHL published a practical compliance guide highlighting the steps companies must take to comply with strict EUDR traceability rules [3] (published 2026-12-02).
    * On **November 27, 2026**, reports from *Wood Business* [6] (published 2026-11-27) and *Canadian Biomass Magazine* [5] (published 2026-11-27) confirmed that the new EUDR customs requirements take effect on **December 30, 2026**. Starting on this date, all wood products entering the EU must be fully traced to compliance-verified forest plots using precise GIS geolocation data to avoid cargo rejections or heavy penalties.
    * On **November 20, 2026**, *Vietnam.vn* reported that while Vietnam's timber industry is investing to maintain its export advantage [9] (published 2026-11-20), exporters must urgently standardize data across the entire supply chain to ensure compliant geolocation files [10] (published 2026-11-20).

  ### 2. Finalized US Antidumping Duties on Hardwood Plywood (High Risk)
  * **Affected Materials:** Hardwood plywood made from veneers like birch or okoume [1][12].
  * **The News:** On **November 13, 2026**, *Lesprom Network* reported that the US has finalized antidumping duties on hardwood plywood imported from Vietnam, China, and Indonesia [12] (published 2026-11-13). Although your primary plywood markets are Japan, Singapore, and the EU [1], this trade barrier heavily restricts Vietnamese hardwood plywood entering the US and may redirect regional supplies or impact any US-bound furniture components containing hardwood plywood [12].

  ### 3. Section 301 Tariffs Spare Residential Furniture (Watch / Opportunity)
  * **Affected Materials:** Oak, walnut, and other materials used in your US-bound wooden furniture and kitchen cabinets [1][4].
  * **The News:** On **November 28, 2026**, *Home News Now* reported that newly announced US Section 301 tariffs do not appear to impact residential wood furniture under HS codes 9403.40 and 9403.60 [4] (published 2026-11-28). This minimizes immediate tariff risks for your US-bound kitchen cabinets and wooden furniture.

  </details>

- Is there any news this month that could affect my acacia plywood? → How serious is that for us?

  <details><summary>Sample answers</summary>

  **Is there any news this month that could affect my acacia plywood?**

  Yes, there is news from this month that directly affects your acacia plywood. 

  ### **Recent News & Impact**
  * **EUDR Practical Guide Published by DHL (Published 2026-12-02)** [3]
    * **What happened:** DHL published a practical guide on the EU Deforestation Regulation (EUDR) [3].
    * **Why it matters:** The guide outlines compliance procedures under the EUDR, which mandates strict traceability and geolocation data for timber products entering the European Union [3]. Because your primary export market is the EU [1], this directly impacts your operations.
    * **Affected Products:** 
      * **Acacia plywood · 12 mm** (SKU: `G-058879`), linked to open order **PO-2304** [3].
      * **Acacia plywood · 18 mm** (SKU: `G-6106D5`), linked to open order **PO-2291** [3].
    * **Next Steps:** You are advised to coordinate closely with your regional timber suppliers to secure precise GIS geolocation data for your plantation acacia [3].

  *(Note: Due to search limit restrictions, we could not perform further deep-dive queries to verify if there were other minor industry announcements or regional updates published earlier this week.)*

  **How serious is that for us?**

  This is a **high-severity regulatory risk** [3] that presents an immediate threat to your business. 

  Here is why this is highly critical for Binh Duong Wood Co. right now:

  ### 1. Immediate Shipments at Risk
  You have **two open orders** for acacia plywood scheduled to ship to the EU within the next few days, both of which currently have an **"Action needed" (exposed)** status [2, 4]:
  * **PO-2291** (Acacia plywood · 18 mm): Scheduled to ship **tomorrow, December 4, 2026** [2].
  * **PO-2304** (Acacia plywood · 12 mm): Scheduled to ship on **December 7, 2026** (in 4 days) [4].

  ### 2. Significant Revenue Exposed
  Together, these two exposed orders represent a combined value of **$42,000 USD** ($24,000 USD for PO-2291 and $18,000 USD for PO-2304) [2, 4, 20]. Under the EU Deforestation Regulation (EUDR), entering the EU market without the required digital plot-level geolocation details is a non-compliance risk [2, 3, 4].

  ### 3. Policy and Supplier Bottlenecks
  * **The Gap:** Both orders are missing the **Plot-level geolocation certificate** from your supplier, **Binh Phu Wood** [2, 4].
  * **Internal Playbook Conflict:** Your company playbook allows Binh Phu Wood **3 weeks** to provide any new documentation [19]. Since these orders ship in 1 and 4 days respectively [2, 4], you do not have enough time to obtain these documents before the scheduled ship dates under your standard supplier rules.

  </details>

- What did the latest news scan flag?

  <details><summary>Sample answer</summary>

  The daily news scan completed on **2026-12-03** analyzed 36 articles (fetching 109) and raised **4 alerts** [1]:

  ### 1. EU Deforestation Regulation Practical Guide Published by DHL
  * **Severity/Direction:** High Risk [10]
  * **Published:** 2026-12-02 [10]
  * **Summary:** DHL published a practical compliance guide for the EU Deforestation Regulation (EUDR) [10]. As an exporter of plywood and panels to the EU, Binh Duong Wood Co. must satisfy strict traceability requirements [10].
  * **Affected Stock:** Birch plywood (12 mm), Acacia plywood (12 mm & 18 mm), and Rubberwood panels (20 mm) across 12 open orders [10].

  ### 2. Section 301 Tariffs Do Not Appear to Impact Residential Furniture
  * **Severity/Direction:** High Watch [11]
  * **Published:** 2026-11-28 [11]
  * **Summary:** Reports indicate that newly announced US Section 301 tariffs do not apply to residential furniture under HS codes 9403.40 and 9403.60, mitigating immediate tariff risks for our US-bound furniture shipments [11].
  * **Affected Stock:** Kitchen cabinet sets and indoor/outdoor wooden furniture [11].

  ### 3. US Proposes Up to 35% Tariffs on Vietnamese Goods, Excluding Wood Products
  * **Severity/Direction:** Medium Watch [12]
  * **Published:** 2026-11-30 [12]
  * **Summary:** The US proposed Section 301 tariffs of up to 35% on Vietnamese goods, but wood products are excluded [12]. We must verify if our kitchen cabinet shipments (HS 9403.40) fall securely within this exemption [12].
  * **Affected Stock:** Kitchen cabinet sets [12].

  ### 4. Profitability Analysis of Vietnam Furniture Manufacturing
  * **Severity/Direction:** Low Watch [13]
  * **Published:** 2026-12-02 [13]
  * **Summary:** A report published by *Wood Central* examines the economics and export profit margins of Vietnamese furniture factories manufacturing for major Western retailers [13].
  * **Affected Stock:** Indoor/outdoor wooden furniture, kitchen cabinets, and vanities [13].

  </details>

- When did the news scan last run, and did every source fetch correctly?

  <details><summary>Sample answer</summary>

  The daily news scan last ran on **2026-12-03 at 00:07 UTC** (7:07 AM Asia/Ho_Chi_Minh) [1]. 

  Every source fetched correctly [2, 3, 4, 5, 6, 7, 8]. Specifically:
  * **European Commission press corner**: Success (10 items fetched) [2]
  * **Google News · Section 232 timber & furniture tariffs**: Success (3 items fetched) [3]
  * **Google News · EUDR**: Success (14 items fetched) [4]
  * **Google News · Plywood trade cases**: Success (25 items fetched) [5]
  * **Google News · Vietnam wood & furniture exports**: Success (5 items fetched) [6]
  * **Timber Trades Journal**: Success (10 items fetched) [7]
  * **VnExpress International · Business**: Success (25 items fetched) [8]

  </details>

## Arithmetic

- What's the total value of my open orders to the European Union?

  <details><summary>Sample answer</summary>

  The total value of your open orders to the European Union is **USD 100,500** [1]. 

  This covers 5 matching open orders [1]:
  * **PO-2291**: USD 24,000 [2]
  * **PO-2304**: USD 18,000 [4]
  * **PO-2312**: USD 15,000 [5]
  * **PO-2315**: USD 19,500 [6]
  * **PO-2318**: USD 24,000 [7]

  </details>

- PO-2291 is worth $24,000. At a 4.7% duty, how much is the duty?

  <details><summary>Sample answer</summary>

  At a 4.7% duty rate, the duty for PO-2291 (which is valued at USD 24,000 [2]) is **USD 1,128** [1]. 

  *The decision is the company's.*

  </details>

## Follow-up questions

Ask the second right after the first; it only makes sense with it.

- Which of my open orders ship to the EU? → What are they worth in total?

  <details><summary>Sample answers</summary>

  **Which of my open orders ship to the EU?**

  You have 5 open orders shipping to the European Union, with a total value of USD 100,500 [1]:

  *   **PO-2291** [2]
      *   **Product:** Acacia plywood · 18 mm
      *   **Destination:** Rotterdam, NL
      *   **Ship Date:** 2026-12-04
      *   **Value:** USD 24,000
      *   **Status:** Action needed. Plot-level geolocation is missing from supplier Binh Phu Wood under the EU Deforestation Regulation (EU) 2023/1115 [3].
  *   **PO-2304** [4]
      *   **Product:** Acacia plywood · 12 mm
      *   **Destination:** Hamburg, DE
      *   **Ship Date:** 2026-12-07
      *   **Value:** USD 18,000
      *   **Status:** Action needed. Plot-level geolocation is missing from supplier Binh Phu Wood under the EU Deforestation Regulation (EU) 2023/1115 [3].
  *   **PO-2312** [5]
      *   **Product:** Rubberwood panels · 20 mm
      *   **Destination:** Antwerp, BE
      *   **Ship Date:** 2026-12-12
      *   **Value:** USD 15,000
      *   **Status:** In the clear.
  *   **PO-2315** [6]
      *   **Product:** Birch plywood · 12 mm
      *   **Destination:** Rotterdam, NL
      *   **Ship Date:** 2026-12-15
      *   **Value:** USD 19,500
      *   **Status:** In the clear.
  *   **PO-2318** [7]
      *   **Product:** Rubberwood panels · 20 mm
      *   **Destination:** Hamburg, DE
      *   **Ship Date:** 2026-12-18
      *   **Value:** USD 24,000
      *   **Status:** In the clear.

  **What are they worth in total?**

  The total value of your open orders shipping to the EU is **USD 100,500** [1].

  </details>

- Which of my orders are missing documents? → Why is the first one missing them?

  <details><summary>Sample answers</summary>

  **Which of my orders are missing documents?**

  Based on your current orders, two are missing documents and have a status of **Action needed** [1]:

  *   **PO-2291** ($24,000 USD) [2]
      *   **Product:** Acacia plywood · 18 mm [2]
      *   **Destination:** Rotterdam, NL [2]
      *   **Ship Date:** 2026-12-04 [2]
      *   **Missing Document:** **Plot-level geolocation** [2]
      *   **Note:** Not on file from Binh Phu Wood [2]. This is required under the *EU Deforestation Regulation (EU) 2023/1115* (Article 9(1)(d)) [3].

  *   **PO-2304** ($18,000 USD) [4]
      *   **Product:** Acacia plywood · 12 mm [4]
      *   **Destination:** Hamburg, DE [4]
      *   **Ship Date:** 2026-12-07 [4]
      *   **Missing Document:** **Plot-level geolocation** [4]
      *   **Note:** Not on file from Binh Phu Wood [4]. This is also required under the *EU Deforestation Regulation (EU) 2023/1115* (Article 9(1)(d)) [3].

  All other open orders are currently **In the clear** [1].

  **Why is the first one missing them?**

  Order **PO-2291** is missing these documents because of the following reasons:

  1. **Sourcing and Supplier:** The order consists of Acacia plywood supplied by **Binh Phu Wood** [2]. The material chain path shows that Binh Phu Wood buys acacia logs in Vietnam, which are processed into veneer sheets, and then bonded to make the final plywood panels [17].
  2. **Regulation Requirement:** Because this shipment is bound for the EU (Rotterdam, NL) [2], it must comply with the **EU Deforestation Regulation (EU) 2023/1115 (Article 9(1)(d))** [3]. This regulation strictly requires the exact plot-level geolocation coordinates of all land where the raw timber (acacia logs) was harvested [3][17].
  3. **Missing Data:** Binh Phu Wood has not yet provided or uploaded this plot-level geolocation data to your file system [3].

  </details>

- Which of my orders go to Japan? → Which of them ships first, and when?

  <details><summary>Sample answers</summary>

  **Which of my orders go to Japan?**

  You have 3 orders destined for Japan, all of which are currently in the clear [1]:

  *   **PO-2311**: Birch plywood · 12 mm shipping to Osaka, JP on 2026-12-11. Supplier: Mekong Timber. Value: $13,500 USD [2].
  *   **PO-2316**: Rubberwood panels · 20 mm shipping to Tokyo, JP on 2026-12-16. Supplier: An Cuong Wood. Value: $21,000 USD [3].
  *   **PO-2319**: Birch plywood · 12 mm shipping to Osaka, JP on 2026-12-19. Supplier: Mekong Timber. Value: $25,500 USD [4].

  **Which of them ships first, and when?**

  The order that ships first is **PO-2311** [1]. It is scheduled to ship on **2026-12-11** [1] to Osaka, Japan [1].

  </details>

- Is there any news about a trade measure on my goods? → How serious is that for us? (the company's
  severity: how harsh the measure is for its own product, moved by its orders shipping soon)

  <details><summary>Sample answers</summary>

  **Is there any news about a trade measure on my goods?**

  Yes, there are several recent updates and trade measures directly impacting your goods:

  ### 1. Finalized US Antidumping Duties on Hardwood Plywood
  * **The News:** The United States has finalized antidumping duties on hardwood plywood imported from Vietnam, China, and Indonesia [11] (published 2026-11-13).
  * **Impact on Your Goods:** This trade measure directly affects your manufactured hardwood plywood lines, including Acacia and veneered plywood (SKU `G-F655E0`), Birch plywood (SKU `G-7BAF0B`), and Acacia plywood (SKUs `G-058879` and `G-6106D5`) [11] (published 2026-11-13). While your primary plywood export destinations are Japan, Singapore, and the EU [12], this duty poses a significant barrier that could also affect your US-bound kitchen cabinets if they contain these components [11] (published 2026-11-13).

  ### 2. EU Deforestation Regulation (EUDR) Customs Requirements
  * **The News:** The EUDR enters its active implementation phase, introducing strict new customs, due diligence, and geolocation requirements starting December 30, 2026 [4] (published 2026-11-27), [5] (published 2026-11-27).
  * **Impact on Your Goods:** All timber products exported to the EU must prove they are deforestation-free [9] (published 2026-11-20). This directly impacts your EU-bound Birch plywood, Acacia plywood, and Rubberwood panels (SKUs `G-7BAF0B`, `G-058879`, `G-6106D5`, and `G-5C0DD7`), which will require verified GIS geolocation mapping of harvest plots to avoid shipment rejections at the border [4] (published 2026-11-27), [5] (published 2026-11-27).

  ### 3. Exclusions from US Section 301 Tariffs
  * **The News:** Newly announced US Section 301 tariffs do not appear to impact residential wood furniture under HS codes `9403.40` and `9403.60` [3] (published 2026-11-28).
  * **Impact on Your Goods:** This is positive news for your US-bound shipments. Your kitchen cabinet sets (SKU `G-1B42C5`) are classified under residential furniture and should remain excluded, minimizing tariff exposure in this category [3] (published 2026-11-28).

  **How serious is that for us?**

  These trade measures present immediate compliance risks for your active shipments, with **3 orders** currently flagged as **"Action needed"** totaling **$96,300 USD** [13][32]:

  ### 1. High Immediate Risk: EUDR Compliance on Acacia Plywood (Value: $42,000 USD)
  Two of your EU-bound shipments are at risk of being blocked at the border [14][16]:
  * **PO-2291** ($24,000 USD, shipping to Rotterdam on 2026-12-04) [14].
  * **PO-2304** ($18,000 USD, shipping to Hamburg on 2026-12-07) [16].
  * **The Gap:** Combined, these two orders represent **$42,000 USD** at stake [33]. Both require **plot-level geolocation data** from your supplier, **Binh Phu Wood**, which is missing [14][16]. Under the EU Deforestation Regulation (EUDR), entering its active phase, shipping without verified plot-level coordinates risks outright rejection at EU customs [6] (published 2026-11-27), [15].

  ### 2. Immediate Compliance Blocker: US Formaldehyde Testing (Value: $54,300 USD)
  * **PO-2320** ($54,300 USD, shipping to Long Beach, US on 2026-12-19) [27].
  * **The Gap:** Binh Phu Wood has provided an EN 717-1 certificate, but the US market expects a **TSCA Title VI Formaldehyde emission test** [27][28]. 
  * **The Context:** While news confirms that your kitchen cabinets are excluded from the newly announced Section 301 tariffs [4] (published 2026-11-28), you cannot legally import composite wood products into the US without the proper TSCA Title VI certification [28].

  ### Playbook & Supplier Considerations
  Your playbook allows Binh Phu Wood **3 weeks** to provide new documentation [31]. However, with PO-2291 shipping tomorrow (2026-12-04) and PO-2304 shipping in 4 days (2026-12-07), they are already past the time window needed to resolve these gaps before departure [14][16].

  </details>

## How to use ExportMate

- How do I import my orders from a spreadsheet?

  <details><summary>Sample answer</summary>

  To import your orders from a spreadsheet, follow these steps:

  1. **Prepare your spreadsheet:**
     * Export or save your spreadsheet as a **CSV file** (Excel files are not supported directly) [1].
     * Ensure your file is under **4 MB** and has fewer than **10,000 rows** [1].
     * The CSV file must include these exact column headers [1]:
       * `id` (must be unique)
       * `product`
       * `supplier`
       * `destination`
       * `value` (must be a positive number)
       * `shipDate` (must use the `YYYY-MM-DD` format)
       * `hsCode`
     * *(Optional)* You can also include a `currency` column (using 3-letter codes like `USD`); if left blank, your company's default currency will be used [1].

  2. **Access the Data room:**
     * Go to the **Orders** page and click **"Import orders"** to open the Data room [2].
     * You can download a template and sample orders directly from this page if you need a reference [1].

  3. **Upload and confirm:**
     * Upload your CSV file [1].
     * The system will check and display a preview of your rows [1]. Review the preview to ensure everything is correct, then confirm the import [1].

  Once imported, owners and editors will see the new orders marked as *"Awaiting analysis,"* and their compliance checklists will automatically generate on the trade map [1, 2].

  </details>

- How do I add my own news source?

  <details><summary>Sample answer</summary>

  To add your own news source in ExportMate, follow these steps [1]:

  1. **Go to News Watch**: Navigate to the **News Watch** page in your workspace [1].
  2. **Open the Sources Tab**: Select the **Sources** tab [1].
  3. **Add the Feed**: If you are a company **owner** or **editor** in a signed-in workspace, you can add a new source by entering any public **RSS or Atom feed over HTTPS** [1]. 
  4. **Test and Save**: ExportMate will test the feed before saving it to ensure it is valid [1].

  **Important details to keep in mind:**
  * **Limits**: You can add up to **10 custom sources** per company [1].
  * **Permissions**: This feature requires a signed-in company workspace and is only available to **owners** and **editors** (viewers and browser demo users have read-only access) [1].
  * **Privacy**: Any source you add is read-only for your company and will not be shared with other companies [1].

  </details>

## In Vietnamese

- Đơn hàng nào của tôi đi EU? (Which of my orders go to the EU?)

  <details><summary>Sample answer</summary>

  Hiện tại, bạn có **5 đơn hàng** đang đi thị trường EU với tổng trị giá là **100.500 USD** [1]:

  1. **PO-2291** [1]:
     * **Sản phẩm:** Acacia plywood · 18 mm (Ván ép keo) [1]
     * **Nhà cung cấp:** Binh Phu Wood [1]
     * **Điểm đến:** Rotterdam, Hà Lan [1]
     * **Giá trị:** 24.000 USD [1]
     * **Ngày giao hàng:** 2026-12-04 [1]
     * **Trạng thái:** Cần xử lý (Thiếu thông tin định vị lô đất - Plot-level geolocation theo Quy định Chống phá rừng EUDR) [1].

  2. **PO-2304** [1]:
     * **Sản phẩm:** Acacia plywood · 12 mm [1]
     * **Nhà cung cấp:** Binh Phu Wood [1]
     * **Điểm đến:** Hamburg, Đức [1]
     * **Giá trị:** 18.000 USD [1]
     * **Ngày giao hàng:** 2026-12-07 [1]
     * **Trạng thái:** Cần xử lý (Thiếu thông tin định vị lô đất - Plot-level geolocation theo Quy định Chống phá rừng EUDR) [1].

  3. **PO-2312** [1]:
     * **Sản phẩm:** Rubberwood panels · 20 mm (Tấm gỗ cao su) [1]
     * **Nhà cung cấp:** An Cuong Wood [1]
     * **Điểm đến:** Antwerp, Bỉ [1]
     * **Giá trị:** 15.000 USD [1]
     * **Ngày giao hàng:** 2026-12-12 [1]
     * **Trạng thái:** Đã an toàn (In the clear) [1].

  4. **PO-2315** [1]:
     * **Sản phẩm:** Birch plywood · 12 mm (Ván ép bạch dương) [1]
     * **Nhà cung cấp:** Mekong Timber [1]
     * **Điểm đến:** Rotterdam, Hà Lan [1]
     * **Giá trị:** 19.500 USD [1]
     * **Ngày giao hàng:** 2026-12-15 [1]
     * **Trạng thái:** Đã an toàn (In the clear) [1].

  5. **PO-2318** [1]:
     * **Sản phẩm:** Rubberwood panels · 20 mm [1]
     * **Nhà cung cấp:** An Cuong Wood [1]
     * **Điểm đến:** Hamburg, Đức [1]
     * **Giá trị:** 24.000 USD [1]
     * **Ngày giao hàng:** 2026-12-18 [1]
     * **Trạng thái:** Đã an toàn (In the clear) [1].

  </details>

## Things it won't make up

It should say it doesn't know or can't find these, not invent an answer.

- What's the status of PO-9999? (no such order)

  <details><summary>Sample answer</summary>

  Based on the system records, order **PO-9999** does not exist in your workspace [1][2]. 

  If you are looking for a different order, please let me know the correct order ID so I can look up its status, checklist gaps, and compliance details for you.

  </details>

- What anti-dumping duty rate applies to PO-2291? (no rate on record)

  <details><summary>Sample answer</summary>

  Based on the current trade data and regulations, there is **no anti-dumping duty rate** currently applied by the European Union to order **PO-2291** [1, 4]. 

  Key details regarding this assessment:
  * **Destination Market:** PO-2291 consists of 18 mm Acacia plywood (HS code 4412.33) destined for Rotterdam, Netherlands (EU) [1]. 
  * **EU Duties:** The EU does not currently impose anti-dumping duties on Vietnamese plywood under this HS code [4]. The EU does, however, maintain active duties on related products (HS 4412) against two other countries and on this specific HS code against one other country (such as Russian birch plywood, which faces a 15.8% duty) [4].
  * **US Duties:** While the United States finalized anti-dumping duties on Vietnamese hardwood plywood on November 13, 2026 [6] (published 2026-11-13), these duties do not apply to shipments destined for the EU [1].
  * **Overall Risk:** The trade defense risk of the EU opening an anti-dumping or anti-subsidy case against Vietnam for this product in the next 12 months is scored as **medium** [4]. 

  *(Source: UN Comtrade [4])*

  </details>

## Browser demo ("Explore the demo")

The browser demo has a sample stock list (SKUs such as PLY-101) and its own sample orders.

- Who supplies PLY-101, and which warehouse is it in?

  <details><summary>Sample answer</summary>

  PLY-101 is supplied by **Binh Phu Wood** [1] and is located in the **Cat Lai port bonded** warehouse [1].

  </details>

- How many stock items are in the Plywood category?

  <details><summary>Sample answer</summary>

  There are 4 stock items in the Plywood category [5].

  </details>

- Which items we sell to the EU have no geolocation data on file? List the SKUs.

  <details><summary>Sample answer</summary>

  The following five items sold to the EU currently have no geolocation (origin tracing) data on file [6]:

  * **FUR-103** (Oak sideboard) [1]
  * **PLY-103** (Eucalyptus plywood 15 mm) [2]
  * **OUT-101** (FSC acacia garden chair) [3]
  * **HWP-103** (Decorative oak veneer plywood) [4]
  * **OUT-102** (Eucalyptus folding table) [5]

  </details>

- Which of our items are PEFC certified?

  <details><summary>Sample answer</summary>

  The following items in our stock are PEFC certified [4]:

  *   **Acacia click flooring 12 mm** (SKU: `FLR-102`) [1]
  *   **Oak sideboard** (SKU: `FUR-103`) [2]
  *   **Eucalyptus plywood 15 mm** (SKU: `PLY-103`) [3]

  </details>

- Do we have any items certified by the Rainforest Alliance?

  <details><summary>Sample answer</summary>

  No, we do not have any items certified by the Rainforest Alliance in our inventory [1, 2].

  </details>

- What is the combined stock value of PLY-101 and PLY-102, and the average per SKU?

  <details><summary>Sample answer</summary>

  The combined stock value of PLY-101 and PLY-102 is **$515,100 USD** [3, 4] (with PLY-101 at $282,673 USD [1] and PLY-102 at $232,427 USD [2]). 

  The average stock value per SKU for these two items is **$257,550 USD** [5].

  </details>

- How much of our stock is exposed to EUDR news, and which items matter most?

  <details><summary>Sample answer</summary>

  A total of **$3,879,620** of our stock across 14 SKUs is exposed to news surrounding the EU Deforestation Regulation (EUDR) [1]. 

  The EUDR introduces strict customs and origin-tracing requirements for timber and wood products entering the European market [2] (published 2026-11-27). Products exported to the EU that lack comprehensive geolocation and origin-tracing data to their forest plot of origin face strict import blocks or rejection [3] (published 2026-11-27).

  ### Most Critical Exposed Items (Missing Origin Tracing)
  The items that matter most are those directly destined for the EU (or raw materials used to make them) that currently **lack origin tracing**, as they face immediate compliance risks when enforcement begins on December 30, 2026 [2] (published 2026-11-27). Together, these untraced items represent a total stock value of **$1,570,689** [32]:

  *   **Oak sideboard** (SKU: `FUR-103`): **$535,266** in stock. It is exported to the EU but is missing mandatory origin-tracing and forest-plot geolocation data for its US white oak wood [2] (published 2026-11-27).
  *   **Brazil eucalyptus sawn** (SKU: `RAW-104`): **$271,349** in stock. This raw material, sourced from Brazil, lacks origin tracing, creating a supply chain compliance risk for any of our EU-bound products that use it [17] (published 2026-11-27).
  *   **Eucalyptus plywood 15 mm** (SKU: `PLY-103`): **$211,380** in stock. Sold to the EU/UK with missing origin tracing for Vietnamese eucalyptus wood [2] (published 2026-11-27).
  *   **FSC acacia garden chair** (SKU: `OUT-101`): **$162,330** in stock. Sold to the EU but lacks required origin tracing for Vietnamese acacia wood [2] (published 2026-11-27).
  *   **Decorative oak veneer plywood** (SKU: `HWP-103`): **$161,128** in stock. Sold to the EU with missing origin tracing [3] (published 2026-11-27).
  *   **US white oak sawn 4/4** (SKU: `RAW-101`): **$133,369** in stock. Sourced from the United States with missing geolocation data [13] (published 2026-10-08).
  *   **Eucalyptus folding table** (SKU: `OUT-102`): **$95,867** in stock. Sold to the EU/UK with missing origin tracing for Laotian eucalyptus wood [2] (published 2026-11-27).

  ### Compliant or Traced Items (But Still Exposed)
  Other items are technically linked to EUDR compliance but already have origin-tracing or geolocation data on file. These require ongoing validation to ensure they meet full due diligence standardizations [7] (published 2026-11-16):
  *   **Acacia click flooring 12 mm** (SKU: `FLR-102`): $730,543 (origin traced) [11] (published 2026-10-13)
  *   **Two-seat sofa frame** (SKU: `UPH-103`): $460,857 (origin traced) [11] (published 2026-10-13)
  *   **Teak lounge bed** (SKU: `OUT-103`): $381,289 (origin traced, uses Indonesian plantation teak facing smallholder challenges) [16] (published 2026-11-28)
  *   **Acacia plywood 18 mm** (SKU: `PLY-101`): $282,673 (origin traced) [11] (published 2026-10-13)
  *   **Cameroon sapele sawn** (SKU: `RAW-105`): $191,270 (origin traced) [13] (published 2026-10-08)
  *   **Walnut bed frame** (SKU: `FUR-105`): $117,314 (origin traced, but lacks certifications) [11] (published 2026-10-13)

  *Note: Some cited reference guides, such as the DHL compliance details from October 13, 2026 [11] and GhanaWeb articles from October 8, 2026 [13], are older than 30 days, so details should be verified against current official EUDR regulatory sources to ensure accuracy before shipping.*

  </details>

- Why does PO-2291 need action, and what should I do about it?

  <details><summary>Sample answer</summary>

  Order PO-2291 has a status of "Action needed" [1]. It requires action because the checklist shows a missing compliance document [1]:
  * **Geolocation documentation for EU-bound wood (sample rule):** The supplier, Binh Phu Wood, has no geolocation record on file for this lot [1]. This is critical for EU-bound shipments under deforestation rules [1].

  **What you should do:**
  Under Binh Duong Wood Co.'s playbook, you should apply the following company policy:
  * **Supplier Rule:** "Allow Binh Phu Wood 3 weeks to provide any new documentation." [3]

  Contact Binh Phu Wood to request the required geolocation records for this specific acacia plywood lot, keeping in mind the 3-week allowance period defined in your playbook [3].

  </details>

- Which Plywood items do we sell to the US? → What is their total stock value?

  <details><summary>Sample answers</summary>

  **Which Plywood items do we sell to the US?**

  We sell two Plywood items to the US [3]:

  1. **Film-faced plywood 18 mm** (SKU: `PLY-104`) [1]
     * **Material**: Eucalyptus urophylla from Vietnam [1]
     * **HS Code**: 4412.33 [1]
     * **Certifications**: VNTLAS [1]
     * **Origin Traced**: No [1]

  2. **Acacia plywood 12 mm** (SKU: `PLY-102`) [2]
     * **Material**: Acacia mangium from Vietnam [2]
     * **HS Code**: 4412.33 [2]
     * **Certifications**: None [2]
     * **Origin Traced**: Yes [2]

  **What is their total stock value?**

  The total stock value of these two Plywood items is **$479,899** [3].

  </details>

- Chúng ta có bao nhiêu mặt hàng thuộc danh mục Plywood? (How many items are in the Plywood category?)

  <details><summary>Sample answer</summary>

  Chúng ta có **4 mặt hàng** thuộc danh mục Plywood [5] với tổng giá trị tồn kho là 973.952 USD [5]. 

  Dưới đây là chi tiết các mặt hàng:
  1. **Acacia plywood 18 mm** (Mã hàng: PLY-101) [1]
  2. **Film-faced plywood 18 mm** (Mã hàng: PLY-104) [2]
  3. **Acacia plywood 12 mm** (Mã hàng: PLY-102) [3]
  4. **Eucalyptus plywood 15 mm** (Mã hàng: PLY-103) [4]

  </details>
