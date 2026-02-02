/**
 * smartSelector.js
 * Locates input fields resiliently by searching for semantic labels (Hindi/English)
 * and finding the spatially associated input field.
 * 
 * @module smartSelector
 */

class SmartSelector {
    constructor() {
        // Common label mappings/synonyms
        this.dictionary = {
            "name": ["Name", "Full Name", "Applicant Name", "Naam", "Pita ka Naam"],
            "dob": ["Date of Birth", "DOB", "Janm Tithi"],
            "mobile": ["Mobile Number", "Phone", "Mobile No", "Mobile"],
            "aadhaar": ["Aadhaar Number", "UID", "Aadhaar No"]
        };
    }

    /**
     * sanitizes text for comparison (lowercase, trimmed)
     */
    _sanitize(text) {
        return text ? text.toLowerCase().trim() : "";
    }

    /**
     * Finds an element by XPath
     * @param {string} xpath 
     */
    _getElementByXPath(xpath) {
        return document.evaluate(xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
    }

    /**
     * Finds the label element containing the specific text.
     * @param {string} labelText 
     */
    _findLabelByText(labelText) {
        // Try precise match first, then contains
        const xpathExact = `//label[normalize-space(text())='${labelText}'] | //*[contains(@class, 'label') and normalize-space(text())='${labelText}']`;
        const exact = this._getElementByXPath(xpathExact);
        if (exact) return exact;

        const xpathContains = `//label[contains(text(), '${labelText}')] | //*[contains(text(), '${labelText}')]`;
        return this._getElementByXPath(xpathContains);
    }

    /**
     * Given a label element, finds the associated input field.
     * Strategy: 
     * 1. 'for' attribute
     * 2. Inside the label
     * 3. Next Sibling (or Next Sibling's child)
     * 4. Parent's Next Sibling (Table structure)
     */
    _findAssociatedInput(labelElement) {
        if (!labelElement) return null;

        // Strategy 1: 'for' attribute
        const forId = labelElement.getAttribute('for');
        if (forId) {
            const input = document.getElementById(forId);
            if (input) return input;
        }

        // Strategy 2: Nested Input
        const nestedInput = labelElement.querySelector('input, select, textarea');
        if (nestedInput) return nestedInput;

        // Strategy 3: Next Sibling logic
        // Often labels are <td>Label</td><td><input></td> or <div>Label</div><div><input></div>
        let sibling = labelElement.nextElementSibling;
        while (sibling) {
            // Check if sibling is input
            if (['INPUT', 'SELECT', 'TEXTAREA'].includes(sibling.tagName)) {
                return sibling;
            }
            // Check deeper
            const deepInput = sibling.querySelector('input, select, textarea');
            if (deepInput) return deepInput;

            sibling = sibling.nextElementSibling;
            if (!sibling) break; // Don't look too far
        }

        // Strategy 4: Parent Traversal (up one level, then search neighbors)
        // Useful for table based layouts: <tr><td>Label</td><td>Input</td></tr>
        const parent = labelElement.parentElement;
        if (parent) {
            let parentSibling = parent.nextElementSibling;
            if (parentSibling) {
                const deepInput = parentSibling.querySelector('input, select, textarea');
                if (deepInput) return deepInput;
            }
        }

        return null;
    }

    /**
     * Main API: Find field by semantic key (e.g., 'name')
     * @param {string} key - The dictionary key (e.g., 'name', 'dob')
     */
    findField(key) {
        const potentialLabels = this.dictionary[key];
        if (!potentialLabels) {
            console.warn(`SmartSelector: No synonyms defined for key '${key}'`);
            return null;
        }

        for (const labelText of potentialLabels) {
            const labelEl = this._findLabelByText(labelText);
            if (labelEl) {
                const inputEl = this._findAssociatedInput(labelEl);
                if (inputEl) {
                    console.log(`SmartSelector: Found input for '${key}' using label '${labelText}'`);
                    return inputEl;
                }
            }
        }

        console.error(`SmartSelector: Could not locate field for '${key}'`);
        return null;
    }
}

module.exports = SmartSelector;
