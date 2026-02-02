/**
 * mainLoop.js
 * The core logic loop stitching all modules together to fulfill the User Story.
 * 
 * Flow:
 * 1. User uploads Doc -> OCR extracts data -> Store in LocalStorage
 * 2. User clicks "Apply" -> Navigates to Portal
 * 3. Detects Form -> Uses SmartSelector to find fields -> Uses GhostTyper to fill.
 * 4. Verifies data.
 */

const GhostTyper = require('./core/ghostTyper');
const SmartSelector = require('./core/smartSelector');
const OCRProcessor = require('./core/ocrProcessor');

// Singleton Instances
const ghost = new GhostTyper();
const selector = new SmartSelector();
const ocr = new OCRProcessor();

async function applicationFlow() {
    console.log("--- Chapter 1: The Trust ---");
    // Mock File Input
    const mockFile = new Blob([""], { type: 'image/png' });
    const userData = await ocr.processDocument(mockFile);
    console.log("Extracted Data:", userData);

    console.log("--- Chapter 2: The Navigation ---");
    // Assume we are on the portal
    // navigateTo('https://pmkisan.gov.in') ...

    // Check if logged in logic...
    const isLoggedIn = document.body.innerText.includes("Logout");
    if (!isLoggedIn) {
        console.log("User not logged in. Handling Login flow...");
        // autoFillCredentials()...
    }

    console.log("--- Chapter 3 & 4: The Ghost in the Machine & Unbreakable Eye ---");

    // Fill Name
    const nameInput = selector.findField('name');
    if (nameInput) {
        console.log("Typing Name...");
        await ghost.typeHumanLike(nameInput, userData.name);

        // Verification (Chapter 5)
        await verifyField(nameInput, userData.name);
    }

    // Fill UID
    const uidInput = selector.findField('aadhaar');
    if (uidInput) {
        console.log("Typing Aadhaar...");
        await ghost.typeHumanLike(uidInput, userData.uid);
        await verifyField(uidInput, userData.uid);
    }

    console.log("--- Chapter 6: The Voice of Trust ---");
    speak(`You are applying as ${userData.name}. Is this correct?`);
}

/**
 * Chapter 5: The Safety Net verification loop
 */
async function verifyField(element, expectedValue) {
    // Wait for JS processing
    await new Promise(r => setTimeout(r, 500));

    const actualValue = element.value;
    if (actualValue !== expectedValue) {
        console.warn(`Mismatch! Expected: ${expectedValue}, Got: ${actualValue}. Retrying...`);
        element.value = ""; // Clear
        await ghost.typeHumanLike(element, expectedValue); // Retry
    } else {
        console.log("Verification Successful.");
    }
}

/**
 * Chapter 6: Mock TTS
 */
function speak(text) {
    if ('speechSynthesis' in window) {
        const msg = new SpeechSynthesisUtterance(text);
        window.speechSynthesis.speak(msg);
    } else {
        console.log(`[TTS]: ${text}`);
    }
}

// Start the show
// applicationFlow();

module.exports = { applicationFlow };
