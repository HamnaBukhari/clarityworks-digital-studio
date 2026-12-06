# Technical case study

## Project brief

Build a coherent portfolio example of a digital consulting website: explain the studio, make its service offering scannable, connect pages through consistent navigation, and demonstrate useful interaction states.

ClarityWorks uses a fictional identity. The published content avoids real client case studies, personal biographies, and unverified business outcomes.

## Constraints

- The experience is content-led and small enough for static hosting.
- Reviewers should be able to run it without an application build process.
- Shared navigation must stay consistent across HTTP hosting and direct-file previews.
- The repository contains no backend service, so the public experience must explain the boundary.
- Portfolio evidence should be inspectable in source, screenshots, and repeatable checks.

## Implementation choices

### A connected visitor journey

The homepage introduces the concept, services organize the offering, and contact provides a sample inquiry flow. The showcase page points to implemented interface examples rather than presenting fabricated customer projects.

The visual system uses navy, cream, and gold tokens; repeated cards and section patterns create continuity. Geometric SVG illustrations support the brand without portraits or client screenshots.

### Shared UI without a frontend framework

Navigation and footer fragments are fetched into placeholders. Generated JavaScript strings provide the same markup during direct-file preview or fragment-request failure. Keeping the fragments canonical and checking generated output addresses the maintenance risk of two representations.

### Asynchronous navigation lifecycle

The shared header arrives after the initial page DOM. A custom event signals completion so mobile-menu and navbar interactions can initialize after insertion. Active navigation sets `aria-current="page"` for the current primary link.

### Visible integration boundaries

A missing backend previously led directly to an endpoint failure. The roadmap now checks for endpoint configuration first and explains that the portfolio preview cannot generate results. Contact and signup previews show local feedback without suggesting a message was delivered.

### Untrusted response handling

Roadmap responses may eventually come from an external service. The renderer builds headings, lists, and paragraphs with DOM nodes, assigning response text through `textContent`. Tests include an HTML injection string and verify that it remains text rather than creating an image element or executing code.

## Verification evidence

| Risk | Evidence |
| --- | --- |
| Missing files and broken section links | All local HTML links, asset references, and anchors are checked |
| Different headers between preview modes | Generated fallback comparison and browser fallback scenarios |
| Project-path deployment failures | Browser suite serves the site beneath its repository URL prefix |
| Mobile layout problems | Seven pages checked at 390px and 1440px for horizontal overflow |
| Accidental form submission | Browser scenarios assert demo feedback and no POST requests |
| Fragile roadmap states | Mocked success, HTTP failure, invalid response, and clipboard denial |
| Unsafe roadmap markup | Injection-shaped response stays text in the DOM |

The repository records implementation and verification, not customer conversion or revenue results. No performance improvement is claimed without a baseline measurement.

## What the work demonstrates

The project combines frontend layout, reusable component boundaries, asynchronous DOM behavior, API contract thinking, safe rendering, failure-state design, and practical delivery documentation. Its value as a portfolio piece is that these decisions can be reviewed directly and reproduced locally.

## Next technical decisions

The next phase would prioritize a real backend contract, server-side controls, a dedicated accessibility audit, and measured performance work. If the content surface expands, build-time fragment composition would remove runtime header requests and improve the no-JavaScript experience.
