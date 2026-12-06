// Optional integration: set window.CLARITYWORKS_ROADMAP_ENDPOINT before this script.
document.addEventListener('DOMContentLoaded', () => {
    const generateBtn = document.getElementById('generateBtn');
    const projectIdea = document.getElementById('projectIdea');
    const result = document.getElementById('roadmapResult');
    const content = document.getElementById('roadmapContent');
    const copyBtn = document.getElementById('copyBtn');
    const errorMessage = document.getElementById('errorMessage');

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.classList.remove('d-none');
    }

    // Render a small Markdown subset as text nodes, never provider-supplied HTML.
    function displayRoadmap(text) {
        content.replaceChildren();
        let list = null;
        text.split('\n').forEach(raw => {
            const line = raw.trim();
            if (!line) { list = null; return; }
            const heading = line.match(/^#{1,2}\s+(.*)/);
            const bullet = line.match(/^[-*]\s+(.*)/);
            const numbered = line.match(/^\d+\.\s+(.*)/);
            if (bullet || numbered) {
                const tag = numbered ? 'OL' : 'UL';
                if (!list || list.tagName !== tag) {
                    list = document.createElement(tag.toLowerCase());
                    list.className = 'roadmap-list';
                    content.appendChild(list);
                }
                const item = document.createElement('li');
                item.textContent = (bullet || numbered)[1];
                list.appendChild(item);
            } else {
                list = null;
                const node = document.createElement(heading ? 'h2' : 'p');
                node.className = heading ? 'text-gold fw-700 mt-4 mb-3' : 'text-navy';
                node.textContent = heading ? heading[1] : line;
                content.appendChild(node);
            }
        });
        result.classList.remove('d-none');
        result.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    generateBtn.addEventListener('click', async () => {
        const idea = projectIdea.value.trim();
        errorMessage.classList.add('d-none');
        result.classList.add('d-none');
        if (idea.length < 20) {
            showError('Please describe your career goal in at least 20 characters.');
            return;
        }
        const endpoint = window.CLARITYWORKS_ROADMAP_ENDPOINT;
        if (!endpoint) {
            showError('Portfolio demo: roadmap generation is unavailable. Your career goal was not sent.');
            return;
        }

        const original = generateBtn.textContent;
        generateBtn.disabled = true;
        generateBtn.textContent = 'Generating...';
        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ idea })
            });
            if (!response.ok) throw new Error('Roadmap service is unavailable. Please try again later.');
            const data = await response.json();
            if (!data.success || typeof data.roadmap !== 'string' || !data.roadmap.trim()) {
                throw new Error('The roadmap service returned an invalid response.');
            }
            displayRoadmap(data.roadmap);
        } catch (error) {
            showError(error.message || 'Unable to generate a roadmap. Please try again.');
        } finally {
            generateBtn.disabled = false;
            generateBtn.textContent = original;
        }
    });

    copyBtn.addEventListener('click', async () => {
        try {
            await navigator.clipboard.writeText(content.innerText);
            copyBtn.textContent = 'Copied!';
            setTimeout(() => { copyBtn.textContent = 'Copy Roadmap'; }, 2000);
        } catch {
            showError('Clipboard access is unavailable. Select and copy the roadmap text manually.');
        }
    });
});
