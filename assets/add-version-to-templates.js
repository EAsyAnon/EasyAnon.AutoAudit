/**
 * Utility script to add version-loader.js to all HTML templates
 */

const fs = require('fs');
const path = require('path');

const templatesDir = path.join(__dirname, '..', 'templates');
const versionLoaderScript = '<script id="version-loader" type="text/javascript" src="{{ url_for(\'static\', filename=\'version-loader.js\') }}"></script>';

function addVersionLoaderToTemplate(templatePath) {
    try {
        let content = fs.readFileSync(templatePath, 'utf8');
        
        // Check if version loader is already included
        if (content.includes('version-loader.js')) {
            console.log(`⏭️  Version loader already exists in ${path.basename(templatePath)}`);
            return false;
        }
        
        // Find the navigator script and add version loader after it
        const navigatorPattern = /<script[^>]*navigator\.js[^>]*><\/script>/i;
        if (navigatorPattern.test(content)) {
            content = content.replace(
                navigatorPattern,
                (match) => `${match}\n${versionLoaderScript}`
            );
        } else {
            // If no navigator script, add before closing head tag
            content = content.replace(
                /<\/head>/i,
                `${versionLoaderScript}\n</head>`
            );
        }
        
        fs.writeFileSync(templatePath, content);
        console.log(`✅ Added version loader to ${path.basename(templatePath)}`);
        return true;
    } catch (error) {
        console.error(`❌ Error updating ${templatePath}:`, error.message);
        return false;
    }
}

function updateAllTemplates() {
    try {
        const templateFiles = fs.readdirSync(templatesDir)
            .filter(file => file.endsWith('.html'))
            .map(file => path.join(templatesDir, file));

        console.log(`🔍 Found ${templateFiles.length} HTML templates`);

        let updatedCount = 0;
        templateFiles.forEach(templatePath => {
            if (addVersionLoaderToTemplate(templatePath)) {
                updatedCount++;
            }
        });

        console.log(`\n📝 Updated ${updatedCount} templates with version loader`);
        console.log('✅ All templates processed!');
    } catch (error) {
        console.error('❌ Error processing templates:', error);
    }
}

// Run if called directly
if (require.main === module) {
    updateAllTemplates();
}

module.exports = { addVersionLoaderToTemplate, updateAllTemplates };