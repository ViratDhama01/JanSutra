# JanSutra Architecture

```mermaid
graph TD
    User[User (Ramesh)] -->|UI Interaction| ExtUI[Extension Popup / App UI]
    ExtUI -->|Commands|  Orch[Orchestrator (Background Script)]
    
    subgraph "Core Logic (Content Script / Puppeteer)"
        Orch -->|Injects| Content[Content Script]
        
        Content --> OCR[OCR Module (Tesseract.js)]
        Content --> Nav[Navigation Macro]
        Content --> Ghost[Ghost Typer]
        Content --> Eye[Smart Selector]
        Content --> Verify[Safety Net / Verification]
        Content --> Voice[TTS Module]
        
        OCR -->|Extracted Data| LocalStore[(Encrypted Local Storage)]
        Ghost -->|Types| ExtSite[Government Portal DOM]
        Eye -->|Locates| ExtSite
        Verify -->|Reads| ExtSite
        Nav -->|Controls| Browser[Browser Navigation]
    end

    subgraph "External World"
        ExtSite
    end

    %% Data Flow
    LocalStore -->|Credentials/Data| Ghost
    Voice -->|Speaks| User
    Verify -->|Alerts| User
```

## Component Description

1.  **Extension UI**: The entry point. Simple buttons like "Apply for PM Kisan".
2.  **Orchestrator**: Managing state, selecting the correct script for the chosen scheme.
3.  **Core Modules**:
    *   **OCR**: Runs in a worker to keep UI responsive. Loads Tesseract models locally.
    *   **Smart Selector**: Scans the DOM for semantic labels to find inputs.
    *   **Ghost Typer**: Dispatches trusted events to specific DOM nodes found by Smart Selector.
    *   **Navigation**: Monitors `window.location` and uses `MutationObserver` to detect page loads/changes.
    *   **Safety Net**: Post-action validation logic.
4.  **Local Storage**: Holds the user's "Digital Locker" (Aadhaar data, etc.).
