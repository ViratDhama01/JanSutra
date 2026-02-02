/**
 * ocrProcessor.js
 * Handles client-side OCR using Tesseract.js and regex-based data extraction for Indian documents.
 * 
 * @module ocrProcessor
 */

// Note: In a real extension, Tesseract.min.js would be imported differently.
// For this module structure, we assume Tesseract is available globally or imported via bundler.
// const Tesseract = require('tesseract.js'); 

class OCRProcessor {
    constructor() {
        this.worker = null;
    }

    async init() {
        // Initialize Tesseract worker
        // In a real implementation, we would point to local .traineddata files to avoid fetching from CDNs
        /*
        this.worker = await Tesseract.createWorker({
            langPath: chrome.runtime.getURL('assets/lang-data'), 
            gzip: false
        });
        */
        console.log("OCRProcessor: Tesseract Worker Initialized (Mock)");
    }

    /**
     * Pre-processes image on a canvas for better OCR accuracy.
     * Applies Grayscale and simple Binarization.
     * @param {string} imageUrl 
     * @returns {Promise<string>} Base64 data URL of processed image
     */
    async _preprocessImage(imageUrl) {
        return new Promise((resolve, reject) => {
            const img = new Image();
            img.crossOrigin = "Anonymous";
            img.onload = () => {
                const canvas = document.createElement('canvas');
                const ctx = canvas.getContext('2d');
                canvas.width = img.width;
                canvas.height = img.height;
                ctx.drawImage(img, 0, 0);

                const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
                const data = imageData.data;

                // Grayscale & Binarization
                for (let i = 0; i < data.length; i += 4) {
                    const avg = (data[i] + data[i + 1] + data[i + 2]) / 3;
                    const threshold = 128;
                    const val = avg > threshold ? 255 : 0; // High contrast B&W
                    data[i] = val;
                    data[i + 1] = val;
                    data[i + 2] = val;
                }

                ctx.putImageData(imageData, 0, 0);
                resolve(canvas.toDataURL());
            };
            img.onerror = reject;
            img.src = imageUrl;
        });
    }

    /**
     * Extracts details using Regex.
     * @param {string} text 
     */
    _parseText(text) {
        const result = {
            raw: text,
            uid: null,
            name: null,
            dob: null,
            gender: null
        };

        // 1. Aadhaar UID (12 digits, often space separated 4-4-4)
        // Regex allows spaces or non-breaking spaces
        const uidRegex = /\b\d{4}\s?\d{4}\s?\d{4}\b/g;
        const uidMatch = text.match(uidRegex);
        if (uidMatch) {
            result.uid = uidMatch[0].replace(/\s/g, '');
        }

        // 2. DOB (DD/MM/YYYY)
        const dobRegex = /\b(\d{2}\/\d{2}\/\d{4})\b/g;
        const dobMatch = text.match(dobRegex);
        if (dobMatch) {
            result.dob = dobMatch[0];
        }

        // 3. Gender
        if (text.match(/MALE|PURUSH/i)) result.gender = "Male";
        else if (text.match(/FEMALE|MAHILA/i)) result.gender = "Female";

        // 4. Name 
        // Heuristic: Often the line below "To" or near "Name" label. 
        // This is complex. For this MVP, we look for a Capitalized generic name pattern if strict labels fail.
        // Or we assume the user crops the card partially.
        // A simple "Name" regex approach:
        // Matches "Name : Ramesh Kumar"
        const nameRegex = /(?:Name|Naam)\s*[:\-\.]?\s*([A-Za-z\s]+)/i;
        const nameMatch = text.match(nameRegex);
        if (nameMatch) {
            result.name = nameMatch[1].trim();
        }

        return result;
    }

    /**
     * Main Function: Process an image file
     * @param {File} fileObject 
     */
    async processDocument(fileObject) {
        // Create object URL
        const url = URL.createObjectURL(fileObject);
        const processedImage = await this._preprocessImage(url);

        // Run OCR
        // const { data: { text } } = await this.worker.recognize(processedImage);

        // Mocking the OCR result for the skeleton
        console.log("OCRProcessor: Running OCR on processed image...");
        const mockText = `
            Government of India
            Name : Ramesh Kumar
            DOB : 12/05/1985
            Gender: Male
            1234 5678 9012
        `;

        return this._parseText(mockText);
    }
}

module.exports = OCRProcessor;
