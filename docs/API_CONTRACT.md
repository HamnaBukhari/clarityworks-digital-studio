# Roadmap API contract

This is the interface expected by the frontend. **The service is not implemented or deployed in this repository.** The public demo has no endpoint configuration.

## Configuration

Define the endpoint before loading `js/roadmap.js`, for example:

```html
<script>
    window.CLARITYWORKS_ROADMAP_ENDPOINT = 'https://your-service.example/api/roadmap/generate';
</script>
<script src="js/roadmap.js"></script>
```

Replace the example URL with a service you control. Cross-origin services must allow the website origin through CORS. A same-origin deployment can use a project-relative endpoint if its hosting platform actually routes API requests. GitHub Pages itself serves static files and does not provide that backend.

Never place an AI-provider secret in this configuration or any public script.

## Request

```http
POST /api/roadmap/generate
Content-Type: application/json
```

```json
{
  "idea": "I want to build accessible web applications and publish my first portfolio."
}
```

The browser requires at least 20 characters after trimming. This is a user-experience check; a real service must independently validate input type, length limits, and allowed request size.

## Successful response

```json
{
  "success": true,
  "roadmap": "# Foundation\n1. Learn semantic HTML\n2. Practice responsive CSS\n\n## Build\n- Create a small project\n- Review keyboard navigation"
}
```

`roadmap` must be a nonempty string. The renderer supports `#` and `##` headings, `-` or `*` bullet lists, numbered lists, and ordinary paragraphs. It treats HTML and unsupported Markdown syntax as text.

## Failure behavior

| Condition | Frontend behavior |
| --- | --- |
| Empty or short goal | Validation message; no request |
| No configured endpoint | Portfolio notice; no request |
| Non-2xx HTTP response | Service-unavailable message |
| Unparseable JSON | Error feedback; button restored |
| Missing, empty, or non-string roadmap | Invalid-response message |
| Network failure | Error feedback; button restored |
| Clipboard denied | Manual-copy instructions |

A service can return an appropriate non-2xx status and an error body, but the frontend deliberately uses its own HTTP failure message rather than displaying raw server errors.

## Production work still needed

Server-side validation, request size limits, rate limiting, request timeouts/cancellation, provider credentials, logging and retention choices, abuse controls, and service monitoring. None are implied by the frontend demo.
