# JanSutra - Technical Requirements Document (TRD)

## 1. Executive Summary
JanSutra is a browser extension/desktop application designed to automate the application process for Indian Government Schemes. It aims to bridge the digital divide by enabling users with limited literacy or technical skills to apply for schemes like PM Kisan and Surya Ghar. The system operates locally, prioritizing privacy and resilience against hostile portal designs (CAPTCHAs, dynamic IDs, etc.).

## 2. User Stories & Technical Requirements

### Chapter 1: The Trust (Local OCR & Privacy)
*   **User Story:** Farmer "Ramesh" drags and drops an Aadhaar card photo. The system extracts details without uploading the image.
*   **Requirement 1.1:** Client-side OCR using `Tesseract.js`.
*   **Requirement 1.2:** Image pre-processing (Grayscale + Binarization) via HTML Canvas.
*   **Requirement 1.3:** Regex-based extraction logic for Indian Documents (Aadhaar UID, Name, DOB, Gender).
*   **Constraint:** Zero-data egress. Processing must happen within the browser context.

### Chapter 2: The Navigation (The Auto-Pilot)
*   **User Story:** Ramesh selects a scheme. The bot navigates, handles logins, and pauses for CAPTCHAs.
*   **Requirement 2.1:** Navigation Macro Engine to detect current URL and state.
*   **Requirement 2.2:** Secure credential auto-fill from local encrypted storage.
*   **Requirement 2.3:** CAPTCHA Detection & Pause mechanism. Execution resumes on URL change (dashboard load).
*   **Requirement 2.4:** Text-based menu navigation (e.g., "Schemes" -> "Agriculture") to avoid brittle CSS selectors.

### Chapter 3: The Ghost in the Machine (Bypassing Restrictions)
*   **User Story:** Forms are filled automatically as if typed by a human.
*   **Requirement 3.1:** "Ghost Typing" utility simulating `keydown`, `keypress`, `keyup`.
*   **Requirement 3.2:** Variable Latency Jitter (50ms-150ms) to evade bot detection.
*   **Requirement 3.3:** Trigger internal JS validation (e.g., `oninput` handlers).
*   **Constraint:** No clipboard paste or direct value assignment (`input.value = "..."`).

### Chapter 4: The Unbreakable Eye (Resilient Selectors)
*   **User Story:** Portal updates IDs (e.g., `id="name_123"` to `id="name_999"`), but the bot continues to work.
*   **Requirement 4.1:** Semantic Selector Strategy avoiding specific IDs or classes.
*   **Requirement 4.2:** Label-based searching (English & Hindi support).
*   **Requirement 4.3:** XPath/Spatial anchoring (Find Label -> Find closest Input).

### Chapter 5: The Safety Net (Accuracy Verification)
*   **User Story:** Verifying data integrity despite network lag or input errors.
*   **Requirement 5.1:** Read-Back & Verify loop. Wait 500ms -> Read DOM -> Compare -> Retry if mismatch.
*   **Requirement 5.2:** Error State Detection (checking for presence of red error text/tooltips).

### Chapter 6: The Voice of Trust (Accessibility)
*   **User Story:** Audio confirmation for illiterate users before submission.
*   **Requirement 6.1:** Text-to-Speech (TTS) integration (Web Speech API).
*   **Requirement 6.2:** Interactive confirmation flow ("Is this correct?" -> Yes/No).

## 3. Technical Constraints
*   **Platform:** Chrome Extension / Electron-based Desktop Wrapper.
*   **Engine:** Playwright / Puppeteer (Headful).
*   **Storage:** LocalStorage / IndexedDB (Encrypted).
*   **Network:** No external API calls for data processing.

## 4. Deliverables
*   Architecture Diagram
*   Core JS Modules: `ghostTyper.js`, `smartSelector.js`, `ocrProcessor.js`
*   Main Logic Pseudocode
