/**
 * Dynamic Version Loader for EAsyAnon AutoAudit
 * Fetches version from package.json via Flask API and updates all version displays
 */

class VersionLoader {
    constructor() {
        this.version = '1.0.0'; // Default fallback version
        this.loadVersion();
    }

    /**
     * Fetch version from Flask API
     */
    async loadVersion() {
        try {
            const response = await fetch('/api/version');
            if (response.ok) {
                const data = await response.json();
                this.version = data.version;
                console.log('✅ Version loaded:', this.version);
                this.updateVersionDisplays();
            } else {
                console.warn('⚠️ Failed to fetch version, using default');
                this.updateVersionDisplays();
            }
        } catch (error) {
            console.error('❌ Error loading version:', error);
            this.updateVersionDisplays();
        }
    }

    /**
     * Update all version displays in the current page
     */
    updateVersionDisplays() {
        // Find all elements with version display patterns
        const versionElements = [
            // Direct ID selector
            document.getElementById('EAsyAnon_AutoAudit__Version_10'),
            // Query selectors for various patterns
            ...document.querySelectorAll('[id*="Version"]'),
            ...document.querySelectorAll('.version-display'),
            ...document.querySelectorAll('[data-version]')
        ].filter(el => el !== null);

        // Also look for spans containing version text
        const spans = document.querySelectorAll('span');
        spans.forEach(span => {
            if (span.textContent && span.textContent.includes('Version:')) {
                versionElements.push(span);
            }
        });

        console.log(`🔍 Found ${versionElements.length} version elements to update`);

        versionElements.forEach(element => {
            if (element && element.textContent) {
                // Update the version text
                const updatedText = element.innerHTML.replace(
                    /Version:\s*[\d.]+/gi,
                    `Version: ${this.version}`
                );
                
                if (updatedText !== element.innerHTML) {
                    element.innerHTML = updatedText;
                    console.log('📝 Updated version display in element:', element.id || element.className);
                }
            }
        });

        // Also check for any data attributes that might need updating
        const versionDataElements = document.querySelectorAll('[data-version]');
        versionDataElements.forEach(element => {
            element.setAttribute('data-version', this.version);
        });
    }

    /**
     * Get current version
     */
    getVersion() {
        return this.version;
    }

    /**
     * Manually refresh version (useful for development)
     */
    refresh() {
        console.log('🔄 Refreshing version...');
        this.loadVersion();
    }
}

// Initialize version loader when DOM is ready
let versionLoader;

function initVersionLoader() {
    versionLoader = new VersionLoader();
    
    // Make it globally accessible for debugging
    window.versionLoader = versionLoader;
    
    console.log('✅ Version loader initialized');
}

// Auto-initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initVersionLoader);
} else {
    initVersionLoader();
}

// Also initialize on window load as backup
window.addEventListener('load', () => {
    if (!versionLoader) {
        initVersionLoader();
    }
});