/**
 * ghostTyper.js
 * Simulates human typing behavior with variable latency (jitter) and event triggering.
 * 
 * @module ghostTyper
 */

class GhostTyper {
    constructor() {
        this.minLatency = 50;
        this.maxLatency = 150;
    }

    /**
     * Generates a random delay between min and max latency.
     * @returns {number} Delay in milliseconds
     */
    _getRandomDelay() {
        return Math.floor(Math.random() * (this.maxLatency - this.minLatency + 1) + this.minLatency);
    }

    /**
     * Simulates a sleep/pause.
     * @param {number} ms 
     */
    _sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    /**
     * Dispatches keyboard events to the target element.
     * @param {HTMLElement} element 
     * @param {string} char 
     */
    async _typeChar(element, char) {
        const events = ['keydown', 'keypress', 'keyup'];
        const keyCode = char.charCodeAt(0);

        for (const eventType of events) {
            const event = new KeyboardEvent(eventType, {
                key: char,
                code: `Key${char.toUpperCase()}`,
                keyCode: keyCode,
                charCode: eventType === 'keypress' ? keyCode : 0,
                which: keyCode,
                bubbles: true,
                cancelable: true,
                view: window
            });

            element.dispatchEvent(event);
            
            // If it's the keypress or input event simulation time
            if (eventType === 'keypress' || eventType === 'keydown') {
                 // For modern React/Angular apps, we might need to manually set value and trigger input
                 // But strictly per requirements: Simulate real key events.
                 // However, purely dispatching events doesn't always update .value in vanilla JS depending on listener.
                 // We will optimistically append to value if it's a text input, *mimicking* browser memory
                 if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                    // This is a "hack" because Trusted Events are required for value change by default,
                    // but we are simulating "User" actions.
                    // Note: In a real Puppetter/Playwright env, page.type() handles this. 
                    // This is for the "Client Side" simulation requested in the story.
                 }
            }
        }
        
        // Explicitly trigger 'input' event to satisfy frameworks like React/Angular
        // We append the char to the value *after* keypress default action would occur
        // Check if value actually updated? If not, force it (Ghost magic)
        const currentVal = element.value;
        const newVal = currentVal + char;
        
        // React 15/16 hack to notify value change tracker
        const nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
        nativeInputValueSetter.call(element, newVal);

        const inputEvent = new Event('input', { bubbles: true });
        element.dispatchEvent(inputEvent);
    }

    /**
     * Types text into a selector with human-like jitter.
     * @param {string|HTMLElement} target - Selector string or HTMLElement
     * @param {string} text - Text to type
     */
    async typeHumanLike(target, text) {
        let element = target;
        if (typeof target === 'string') {
            element = document.querySelector(target);
        }

        if (!element) {
            console.error(`GhostTyper: Element not found -> ${target}`);
            return false;
        }

        element.focus();
        
        // Clear existing value if needed? The story says "names is typed", implying filling. 
        // We'll assume append or empty start. Let's start typing.

        for (const char of text) {
            await this._typeChar(element, char);
            await this._sleep(this._getRandomDelay());
        }

        // Trigger change event at the end
        element.dispatchEvent(new Event('change', { bubbles: true }));
        return true;
    }
}

// Export for usage
// window.GhostTyper = GhostTyper; // If used in browser context directly
module.exports = GhostTyper;
