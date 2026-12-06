# Verification

## Source checks

Run `python scripts/validate.py` with Python 3.10+ and Node.js installed.

The dependency-free validator checks all ten root HTML files, including fragments and the page template, for missing local targets, missing fragment anchors, duplicate IDs, and root-relative links that would fail on a GitHub project site. It checks generated component consistency and uses Node.js to parse both external and inline JavaScript.

It does not fetch external links or validate the whole CSS/HTML specification.

## Browser checks

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tests/browser_smoke.py
```

The browser suite starts and stops its own local server on an available port. It serves the website below `/clarityworks-digital-studio/`. On Windows with Chrome installed at its usual location, it uses that browser; otherwise it uses Playwright Chromium.

Scenarios cover:

- All seven public pages at 1440px and 390px widths.
- Header/footer insertion, primary active links, visible headings, loaded images, and horizontal overflow.
- The mobile Bootstrap navigation menu.
- Contact and signup acknowledgements with no outgoing submission requests.
- Short roadmap input and the unconfigured public-demo state.
- A mocked successful request and its exact JSON payload.
- Numbered lists, bullet lists, and safe handling of HTML-shaped response text.
- HTTP failure, malformed response shape, button recovery, and clipboard denial.
- Fragment-fetch failure recovery and direct-file preview.
- Absence of uncaught page errors during these scenarios.

Success responses in the suite are test fixtures, not evidence of a deployed AI service. No real form submission or AI request is made.

## Screenshots

Run `python tests/browser_smoke.py --screenshots` to refresh desktop homepage, services, roadmap, and mobile homepage captures in `docs/images/`. Screenshot capture uses reduced-motion preferences and disables animations for capture; it is not a pixel-diff regression test.

## Continuous integration

`quality.yml` runs source and browser checks on pushes to `main` and pull requests. `pages.yml` validates source before publishing static assets. The two workflows are independent; browser tests are not yet a deployment gate.

The workflows pin Ubuntu 24.04 rather than a moving `ubuntu-latest` image so the runner remains compatible with the pinned Playwright version.

## Limits and manual follow-up

The browser suite needs network access for CDN resources. It currently targets Chromium rather than a cross-browser matrix. It does not prove screen-reader compatibility, WCAG conformance, SEO ranking, backend security, real email delivery, or a performance target. Dedicated accessibility, keyboard, and performance audits remain future work.
