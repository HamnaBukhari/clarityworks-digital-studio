# Deployment and maintenance

## GitHub Pages

The portfolio is published from `main` through `.github/workflows/pages.yml`. The repository's Pages source must be set to **GitHub Actions**.

The workflow validates the source, copies the seven public pages plus shared fragments, CSS, JavaScript, and SVGs into a staging directory, uploads a Pages artifact, and deploys it. Documentation, test tooling, account state, and local raster references do not enter the hosting artifact.

The configured public address is:

```text
https://hamnabukhari.github.io/clarityworks-digital-studio/
```

Pages configuration follows [GitHub's custom workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Update content

1. Edit the page or CSS file.
2. If changing `nav.html` or `footer.html`, regenerate with `python scripts/sync_components.py`.
3. Run `python scripts/validate.py` and the relevant browser scenarios.
4. Commit and push to `main`.
5. Check the quality workflow and Pages deployment results.

## Add a page

Start from `page-template.html`. Use project-relative asset paths, provide one clear page heading and description, and include shared component placeholders. Link the new page from the relevant existing page.

Update the deployment page allowlist, browser page list, and README route map. Run component generation if navigation changed.

## Roll back

Use `git revert` on the unwanted commit, then push the revert to `main`. This produces a new deployment from the restored source without rewriting repository history.

## Integrations

The public preview has no roadmap endpoint or chatbot script configured. A real roadmap API requires a separate backend and the configuration described in [the API contract](API_CONTRACT.md). Contact and signup handlers deliberately remain local-only until a real delivery workflow is implemented.
