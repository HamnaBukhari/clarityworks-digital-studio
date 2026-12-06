# ClarityWorks — Digital Studio Website

**A responsive consulting website that turns a complex service offering into a clear visitor journey.** Built with HTML, CSS, Bootstrap, and vanilla JavaScript, with reusable page components, an integration-ready roadmap interface, and automated browser checks.

[![Quality checks](https://github.com/HamnaBukhari/clarityworks-digital-studio/actions/workflows/quality.yml/badge.svg)](https://github.com/HamnaBukhari/clarityworks-digital-studio/actions/workflows/quality.yml)
[![Deployment](https://github.com/HamnaBukhari/clarityworks-digital-studio/actions/workflows/pages.yml/badge.svg)](https://github.com/HamnaBukhari/clarityworks-digital-studio/actions/workflows/pages.yml)

[Live demo](https://hamnabukhari.github.io/clarityworks-digital-studio/) · [Architecture](docs/ARCHITECTURE.md) · [Technical case study](docs/CASE_STUDY.md) · [API contract](docs/API_CONTRACT.md)

![ClarityWorks homepage on desktop](docs/images/index-desktop.png)

## Review in 90 seconds

1. **Explore the experience:** browse the [live demo](https://hamnabukhari.github.io/clarityworks-digital-studio/), resize the navigation, and try the contact preview.
2. **Inspect a design decision:** see how [shared components](js/load-components.js) recover when fragment requests fail, with generated fallbacks checked for drift.
3. **Inspect an engineering detail:** [roadmap rendering](js/roadmap.js) uses text nodes rather than inserting service responses as HTML.
4. **Check the evidence:** [browser tests](tests/browser_smoke.py) cover responsive layouts, navigation, demo forms, mocked API responses, and failure states.

## The problem

A consulting website needs to explain unfamiliar services, establish a consistent visual identity, and guide visitors toward a useful next step. It also needs to be easy to maintain without a large application stack.

ClarityWorks explores that problem through a fictional studio brand: a connected set of pages for discovery, service exploration, interface examples, and contact. The implementation keeps the runtime small while making integration boundaries explicit.

## What this project demonstrates

| Capability | Implementation |
| --- | --- |
| Responsive interface development | Bootstrap grid, custom CSS tokens, mobile navigation, responsive cards |
| Reusable UI architecture | Shared navigation/footer fragments with generated direct-file fallbacks |
| Interaction design | Scroll effects, card interactions, countdown, form validation, status feedback |
| API integration patterns | Configurable endpoint, JSON request contract, loading and error states |
| Safe content rendering | Roadmap output is built with DOM elements and `textContent` |
| Maintainability | Component generation script, architecture notes, setup guide, documented limitations |
| Quality and delivery | Local link checks, script syntax checks, Playwright regression checks, GitHub Actions |

## Project scope

ClarityWorks is a **fictional portfolio concept**, created to showcase frontend implementation. Company descriptions and service offerings are illustrative.

- The seven public pages and their local interface interactions are implemented.
- Contact and signup forms validate in the browser and show a demo acknowledgement. They do not submit or store personal information.
- The roadmap interface supports a documented API contract, but **no AI service or backend is included**. The public demo sends no roadmap requests.
- Successful roadmap results are exercised with mocked responses in the tests. They are not presented as a live AI feature.
- There is no database, authentication system, analytics service, or production security certification in this repository.
- Visual assets in the published website are geometric SVG illustrations. No real client case studies, portraits, or claimed business results are presented.

## Screens and visitor journey

| Page | Purpose |
| --- | --- |
| `index.html` | Introduce the studio concept and guide visitors to services or contact |
| `about.html` | Explain the studio approach: discover, design, deliver |
| `services.html` | Present sample consulting and digital service offerings |
| `portfolio.html` | Showcase the website and roadmap interface patterns |
| `contact.html` | Demonstrate an accessible, labeled project inquiry form |
| `coming-soon.html` | Demonstrate a sample countdown and signup form |
| `roadmap-generator.html` | Demonstrate validation, integration boundaries, and result states |

<details>
<summary>More screenshots</summary>

### Services

![Services page](docs/images/services-desktop.png)

### Roadmap preview

![Roadmap interface](docs/images/roadmap-generator-desktop.png)

### Mobile homepage

<img src="docs/images/index-mobile.png" alt="ClarityWorks homepage at a 390-pixel viewport" width="330">

</details>

## Technology

| Layer | Choice |
| --- | --- |
| Content and structure | HTML5 |
| Layout and visual system | CSS custom properties and Bootstrap 5.3.3 |
| Browser behavior | Vanilla JavaScript, Fetch API, Intersection Observer, Clipboard API |
| Icons | Font Awesome 6.5.1 via CDN |
| Local preview | Python standard-library HTTP server |
| Automated checks | Python, Node.js syntax checking, Playwright |
| Hosting | GitHub Pages with GitHub Actions |

There is no package installation or build step required to run the website. Internet access is needed for the CDN styles, icons, and Bootstrap script. Python and Node.js are development tools, not production application servers.

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/HamnaBukhari/clarityworks-digital-studio.git
cd clarityworks-digital-studio
python -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://localhost:8000). Stop the server with `Ctrl+C`.

On Windows, `server.bat` also starts the included preview server. Opening an HTML file directly works through the embedded shared-component fallback, although HTTP preview is preferable for testing.

## Architecture at a glance

```mermaid
flowchart TD
    Visitor[Visitor browser] --> Pages[Seven HTML pages]
    Pages --> Theme[Shared CSS and SVG assets]
    Pages --> Loader[Component loader]
    Loader --> Fragments[nav.html and footer.html]
    Loader -. fetch fails or file preview .-> Embedded[Generated components.js fallback]
    Pages --> Interactions[Vanilla JavaScript interactions]
    Interactions --> Forms[Local-only demo form feedback]
    Interactions --> Roadmap[Roadmap UI state and safe rendering]
    Roadmap -. explicitly configured only .-> API[External roadmap API: not included]
    Source[Repository source] --> Checks[Validation and browser tests]
    Source --> Publish[Validated static deployment artifact]
    Publish --> Hosting[GitHub Pages]
    Hosting --> Visitor
```

Read the [architecture document](docs/ARCHITECTURE.md) for component loading, data flow, trust boundaries, deployment, and tradeoffs.

## Development and verification

Requires Node.js for script syntax checks. Browser checks additionally require the development dependencies.

```bash
# After editing nav.html or footer.html:
python scripts/sync_components.py

# Validate local links, anchors, component sync, and all JavaScript syntax:
python scripts/validate.py

# Install test tooling and its browser:
python -m pip install -r requirements-dev.txt
python -m playwright install chromium

# Run browser regression checks:
python tests/browser_smoke.py

# Refresh the screenshots used in this README:
python tests/browser_smoke.py --screenshots
```

Tests serve the site under `/clarityworks-digital-studio/`, matching project-site hosting rather than assuming deployment at the domain root. API responses are mocked; no live AI credentials are needed.

See [verification details](docs/TESTING.md) for coverage and practical limits.

## Repository structure

```text
.
├── *.html                  # Public pages, shared fragments, and page template
├── css/style.css           # Visual system, layouts, and responsive styling
├── js/
│   ├── components.js       # Generated direct-file fallback fragments
│   ├── load-components.js  # Fragment loading, fallback, and active navigation
│   ├── interactive.js      # Scroll, card, and navigation interactions
│   ├── demo-forms.js       # Local-only form acknowledgements
│   └── roadmap.js          # Roadmap request and display states
├── images/*.svg            # Published geometric illustrations
├── scripts/                # Component generation and source validation
├── tests/browser_smoke.py  # Browser regression scenarios
├── docs/                   # Architecture, case study, deployment, and screenshots
├── .github/workflows/      # Quality checks and static deployment
└── server.py               # Optional local preview helper
```

## Engineering decisions

- **Static pages:** suit a small, content-led website with no user accounts or persistent application state.
- **Shared fragments with fallbacks:** centralize navigation while supporting direct-file previews. A generation script prevents the two representations from drifting.
- **Explicit demo states:** visitors can evaluate interfaces without accidentally submitting details or encountering unexplained missing endpoints.
- **Text-based roadmap rendering:** keeps returned strings from becoming executable HTML while supporting headings and lists.
- **Allowlisted deployment files:** publish the website without publishing local tooling state, test code, or original local raster references.

## Next iterations

These are planned improvements, not shipped features:

- Add a real roadmap service with server-side validation, timeouts, rate limits, and provider credentials kept on the server.
- Integrate a contact delivery service with consent, abuse controls, and explicit retention rules.
- Run a dedicated accessibility audit and expand keyboard and screen-reader checks.
- Measure performance before setting a performance budget; optimize font loading and CSS based on evidence.
- Consider build-time fragment composition if the number of pages grows.

## Author

**Hamna Bukhari** · [GitHub profile](https://github.com/HamnaBukhari)

For a ready-to-adapt project description and interview discussion points, see [portfolio copy](docs/PORTFOLIO.md). For reuse considerations, see [asset and source notes](docs/RIGHTS.md).
