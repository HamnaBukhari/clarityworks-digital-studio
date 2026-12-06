# Architecture

## System boundary

ClarityWorks is a static multi-page frontend. The production artifact consists of HTML, CSS, JavaScript, and SVG files served by GitHub Pages. Python is used for local preview and checks. It does not implement business APIs.

The application has no database or authentication layer. Page navigation uses normal links; it is not a single-page application.

## Component map

| Component | Responsibility | Entry point |
| --- | --- | --- |
| HTML pages | Page content, semantic elements, forms, and script composition | Root `.html` files |
| Visual system | Shared colors, spacing, cards, sections, animations, and responsive rules | `css/style.css` |
| Canonical fragments | Navigation and footer markup | `nav.html`, `footer.html` |
| Fallback generator | Converts canonical fragments to a JavaScript object | `scripts/sync_components.py` |
| Component loader | Fetches fragments, falls back locally, marks the current page | `js/load-components.js` |
| Interaction layer | Scroll observations, card effects, mobile menu behavior | `js/interactive.js` |
| Form preview | Prevents submission and provides local status feedback | `js/demo-forms.js` |
| Roadmap interface | Validates input, optionally requests data, displays results | `js/roadmap.js` |
| Verification | Checks links, syntax, fallback drift, and browser behavior | `scripts/validate.py`, `tests/browser_smoke.py` |

## Page and component lifecycle

```mermaid
sequenceDiagram
    participant Browser
    participant HTML as Page HTML
    participant Loader as Component loader
    participant Host as Static host
    participant Fallback as Generated components
    Browser->>HTML: Navigate to a page
    HTML->>Loader: DOMContentLoaded
    par Shared fragments
        Loader->>Host: GET nav.html
        Loader->>Host: GET footer.html
    end
    alt HTTP requests succeed
        Host-->>Loader: HTML fragments
    else Fragment request fails or file protocol is used
        Loader->>Fallback: Read local fragment strings
        Fallback-->>Loader: Equivalent markup
    end
    Loader->>HTML: Populate placeholders
    Loader->>HTML: Set active navigation and aria-current
    Loader->>Browser: Dispatch componentsLoaded
```

`nav.html` and `footer.html` are the source of truth. After editing them, run `python scripts/sync_components.py`. The validator compares the generated file against fresh output and fails if it is stale.

The loader runs the two fragment operations in parallel. Component-dependent navigation behavior is attached after the `componentsLoaded` event, addressing the timing difference between a page's initial DOM and asynchronously inserted navigation.

This fallback supports failed fragment requests; it is not a complete offline mode. CDN resources still require connectivity or a browser cache.

## Roadmap state and data flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> ValidationError: Fewer than 20 trimmed characters
    Idle --> DemoNotice: No endpoint configured
    Idle --> Loading: Valid input and configured endpoint
    Loading --> Success: Valid successful JSON response
    Loading --> ServiceError: Network, HTTP, JSON, or schema failure
    Success --> CopyFeedback: Clipboard write succeeds
    Success --> CopyError: Clipboard unavailable or denied
    ValidationError --> Idle: Edit input and retry
    DemoNotice --> Idle: Edit input
    ServiceError --> Idle: Retry
```

The roadmap interface reads an optional `window.CLARITYWORKS_ROADMAP_ENDPOINT`. With no configuration, it displays a portfolio notice and makes no request. Tests configure a local URL and intercept it with mock responses.

With a configured endpoint, the frontend sends `{ "idea": "..." }`, disables the button, handles HTTP and response-shape errors, renders the returned text, and restores the button in `finally`. Only a simple heading/list/paragraph subset is supported. All returned content is assigned through `textContent`.

See the [API contract](API_CONTRACT.md) for request and response examples. A backend, AI provider, persistence layer, and production controls are outside the implemented boundary.

## Data and trust boundaries

- Contact and signup inputs remain in the page. The preview handlers prevent native submission; the fields also have no submission `name` attributes.
- Roadmap input leaves the browser only when a developer explicitly configures an endpoint and a visitor submits valid input.
- Remote roadmap strings are treated as untrusted text. They are never passed to `innerHTML`.
- Shared fragments are trusted, repository-controlled markup and are inserted as HTML. They are not user-generated content.
- Bootstrap and Font Awesome load from third-party CDNs. Some pages also request Google Fonts. This creates third-party resource requests even though application forms do not submit data.
- An optional chatbot script configuration exists in the loader. It is unset in the portfolio; no chatbot loads by default. Enabling it executes third-party code and should be treated as a separate integration decision.
- No secret belongs in a browser script. Any future provider key belongs in a backend environment.

## Deployment

```mermaid
flowchart LR
    Commit[Push to main] --> Validate[Source validation]
    Validate --> Package[Copy allowlisted website files]
    Package --> Artifact[GitHub Pages artifact]
    Artifact --> Deploy[GitHub Pages deployment]
    Commit --> Quality[Separate browser regression workflow]
```

The deployment workflow performs source validation before publishing. The separate quality workflow runs the browser suite. Browser checks are not currently a deployment prerequisite; making deployment depend on the full suite is a documented next improvement.

Only public page files, shared fragments, CSS, JavaScript, and SVG illustrations enter the hosting artifact. Local account state, development scripts, documentation, and raster references are excluded. Project-relative URLs allow the site to work beneath a repository path.

## Decisions and tradeoffs

| Decision | Benefit | Cost / next threshold |
| --- | --- | --- |
| HTML and vanilla JavaScript | Direct inspection, no production build toolchain | Repeated page shells; consider a static generator if page count grows |
| Runtime shared fragments | Small reusable component boundary | JavaScript required for navigation; build-time composition would improve first render |
| Generated embedded fallback | Direct-file previews and request-failure recovery | Generated source must remain synchronized; automated checks enforce this |
| Bootstrap plus custom CSS | Predictable layout primitives and a distinct theme | Large stylesheet and CDN dependency; measure before optimizing |
| Local-only demo forms | Reviewable UI without a delivery service | No real lead capture; product wording makes that explicit |
| Simple roadmap renderer | No remote HTML execution; small implementation | Limited formatting, no rich Markdown or streaming |

## Known limits

There is no request timeout or cancellation in the roadmap frontend yet, no security certification, and no measured conversion or performance improvement. Responsive checks target Chromium at two widths. Accessibility attributes and reduced-motion support are useful foundations, not an audited accessibility conformance claim.
