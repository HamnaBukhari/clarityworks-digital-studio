// Load Navigation and Footer into pages
// Works with both HTTP server and file:// protocol
(function() {
    // Check if we're using file:// protocol
    const isFileProtocol = window.location.protocol === 'file:';
    // Opt in only when deploying an authorized live chatbot.
    const CHATBOT_SRC = window.CLARITYWORKS_CHATBOT_SRC;

    // Load component using fetch (for HTTP servers)
    function loadComponentViaFetch(id, file) {
        return fetch(file)
            .then(response => {
                if (!response.ok) {
                    throw new Error(`Failed to load ${file}`);
                }
                return response.text();
            })
            .then(data => {
                const placeholder = document.getElementById(id);
                if (placeholder) {
                    placeholder.innerHTML = data;
                }
                return true;
            })
            .catch(error => {
                console.warn(`Fetch failed for ${file}, trying embedded components...`);
                return false;
            });
    }

    // Load component from embedded JavaScript (for file:// protocol)
    function loadComponentEmbedded(id, componentType) {
        if (typeof ClarityWorksComponents !== 'undefined' && ClarityWorksComponents[componentType]) {
            const placeholder = document.getElementById(id);
            if (placeholder) {
                placeholder.innerHTML = ClarityWorksComponents[componentType];
                return true;
            }
        }
        return false;
    }

    function loadComponent(id, file, componentType) {
        // Try fetch first (works with HTTP server)
        if (!isFileProtocol) {
            return loadComponentViaFetch(id, file).then(success => {
                if (!success && componentType) {
                    // Fallback to embedded if fetch fails
                    return loadComponentEmbedded(id, componentType);
                }
                return success;
            });
        } else {
            // Use embedded components for file:// protocol
            return Promise.resolve(loadComponentEmbedded(id, componentType));
        }
    }

    function updateActiveNav() {
        const currentPath = window.location.pathname;
        const currentPage = currentPath.split('/').pop() || 'index.html';
        const navLinks = document.querySelectorAll('.nav-link');

        navLinks.forEach(link => {
            link.classList.remove('active');
            link.removeAttribute('aria-current');
            if (link.classList.contains('btn-nav')) return;
            const linkHref = link.getAttribute('href');
            if (!linkHref) return;

            // Handle relative paths
            let hrefPath;
            try {
                if (linkHref.startsWith('http') || linkHref.startsWith('//')) {
                    const target = new URL(linkHref, window.location.href);
                    if (target.origin !== window.location.origin) return;
                    hrefPath = target.pathname;
                } else {
                    // For relative paths, resolve against current location
                    if (isFileProtocol) {
                        // For file:// protocol, just use the filename
                        hrefPath = linkHref.split('?')[0].split('#')[0];
                    } else {
                        const baseUrl = window.location.origin + window.location.pathname.substring(0, window.location.pathname.lastIndexOf('/'));
                        hrefPath = new URL(linkHref, baseUrl + '/').pathname;
                    }
                }
            } catch (e) {
                // Fallback for relative paths
                hrefPath = linkHref.split('?')[0].split('#')[0];
            }

            const hrefPage = hrefPath.split('/').pop() || 'index.html';

            // For file:// protocol, compare filenames
            if (isFileProtocol) {
                const currentFileName = currentPath.split('\\').pop().split('/').pop() || 'index.html';
                const linkFileName = hrefPath.split('\\').pop().split('/').pop() || 'index.html';

                if (currentFileName === linkFileName ||
                    (currentFileName === 'index.html' && (linkFileName === 'index.html' || linkHref === 'index.html'))) {
                    link.classList.add('active');
                    link.setAttribute('aria-current', 'page');
                }
            } else {
                // Normalize paths for comparison (HTTP)
                const normalizedCurrent = currentPath.replace(/\/$/, '') || '/';
                const normalizedHref = hrefPath.replace(/\/$/, '') || '/';

                // Check if paths match
                if (normalizedCurrent === normalizedHref ||
                    (normalizedCurrent === '/' && (hrefPage === 'index.html' || normalizedHref === '/')) ||
                    (currentPage === 'index.html' && (hrefPage === 'index.html' || linkHref === 'index.html' || linkHref === '/'))) {
                    link.classList.add('active');
                    link.setAttribute('aria-current', 'page');
                }
            }
        });
    }

    function ensureChatbot() {
        if (!CHATBOT_SRC || document.querySelector('script[data-clarityworks-chatbot]')) {
            return;
        }

        const script = document.createElement('script');
        script.src = CHATBOT_SRC;
        script.async = true;
        script.setAttribute('data-clarityworks-chatbot', 'true');
        document.body.appendChild(script);
    }

    // Initialize interactive features after components load
    function initAfterLoad() {
        updateActiveNav();
        ensureChatbot();

        // Re-initialize interactive features if the script exists
        if (typeof window.initInteractiveFeatures === 'function') {
            window.initInteractiveFeatures();
        }

        // Trigger custom event for other scripts
        window.dispatchEvent(new CustomEvent('componentsLoaded'));
    }

    // Load components when DOM is ready
    function loadComponents() {
        const navPromise = document.getElementById('nav-placeholder')
            ? loadComponent('nav-placeholder', 'nav.html', 'nav')
            : Promise.resolve(false);

        const footerPromise = document.getElementById('footer-placeholder')
            ? loadComponent('footer-placeholder', 'footer.html', 'footer')
            : Promise.resolve(false);

        Promise.all([navPromise, footerPromise]).then(() => {
            // Small delay to ensure DOM is updated
            setTimeout(initAfterLoad, 50);
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', loadComponents);
    } else {
        loadComponents();
    }
})();
