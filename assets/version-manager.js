/**
 * Version Manager for EAsyAnon AutoAudit
 * Handles dynamic versioning across the application
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

class VersionManager {
    constructor() {
        this.packagePath = path.join(__dirname, '..', 'package.json');
        this.templatesDir = path.join(__dirname, '..', 'templates');
        this.versionFilePath = path.join(__dirname, '..', 'version.json');
    }

    /**
     * Get current version from package.json
     */
    getCurrentVersion() {
        try {
            const packageJson = JSON.parse(fs.readFileSync(this.packagePath, 'utf8'));
            return packageJson.version;
        } catch (error) {
            console.error('Error reading package.json:', error);
            return '1.0.0';
        }
    }

    /**
     * Get build information including git details
     */
    getBuildInfo() {
        let gitHash = 'unknown';
        let gitBranch = 'unknown';
        let buildDate = new Date().toISOString();

        try {
            gitHash = execSync('git rev-parse --short HEAD', { encoding: 'utf8' }).trim();
            gitBranch = execSync('git rev-parse --abbrev-ref HEAD', { encoding: 'utf8' }).trim();
        } catch (error) {
            console.warn('Git information not available:', error.message);
        }

        return {
            version: this.getCurrentVersion(),
            gitHash,
            gitBranch,
            buildDate,
            buildNumber: this.generateBuildNumber()
        };
    }

    /**
     * Generate build number based on current date/time
     */
    generateBuildNumber() {
        const now = new Date();
        const year = now.getFullYear().toString().slice(-2);
        const month = String(now.getMonth() + 1).padStart(2, '0');
        const day = String(now.getDate()).padStart(2, '0');
        const hour = String(now.getHours()).padStart(2, '0');
        const minute = String(now.getMinutes()).padStart(2, '0');
        
        return `${year}${month}${day}.${hour}${minute}`;
    }

    /**
     * Update package.json version
     */
    updatePackageVersion(newVersion) {
        try {
            const packageJson = JSON.parse(fs.readFileSync(this.packagePath, 'utf8'));
            packageJson.version = newVersion;
            fs.writeFileSync(this.packagePath, JSON.stringify(packageJson, null, 2));
            console.log(`✅ Updated package.json version to ${newVersion}`);
            return true;
        } catch (error) {
            console.error('❌ Error updating package.json:', error);
            return false;
        }
    }

    /**
     * Increment version (patch, minor, or major)
     */
    incrementVersion(type = 'patch') {
        const currentVersion = this.getCurrentVersion();
        const [major, minor, patch] = currentVersion.split('.').map(Number);

        let newVersion;
        switch (type) {
            case 'major':
                newVersion = `${major + 1}.0.0`;
                break;
            case 'minor':
                newVersion = `${major}.${minor + 1}.0`;
                break;
            case 'patch':
            default:
                newVersion = `${major}.${minor}.${patch + 1}`;
                break;
        }

        return newVersion;
    }

    /**
     * Save build information to version.json
     */
    saveBuildInfo() {
        const buildInfo = this.getBuildInfo();
        try {
            fs.writeFileSync(this.versionFilePath, JSON.stringify(buildInfo, null, 2));
            console.log('✅ Build information saved to version.json');
            return buildInfo;
        } catch (error) {
            console.error('❌ Error saving build info:', error);
            return null;
        }
    }

    /**
     * Load build information from version.json
     */
    loadBuildInfo() {
        try {
            if (fs.existsSync(this.versionFilePath)) {
                return JSON.parse(fs.readFileSync(this.versionFilePath, 'utf8'));
            }
        } catch (error) {
            console.warn('Could not load build info:', error.message);
        }
        
        // Fallback to current info
        return this.getBuildInfo();
    }

    /**
     * Get all HTML template files
     */
    getTemplateFiles() {
        try {
            return fs.readdirSync(this.templatesDir)
                .filter(file => file.endsWith('.html'))
                .map(file => path.join(this.templatesDir, file));
        } catch (error) {
            console.error('Error reading templates directory:', error);
            return [];
        }
    }

    /**
     * Update version in all HTML templates
     */
    updateTemplateVersions(buildInfo) {
        const templateFiles = this.getTemplateFiles();
        let updatedCount = 0;

        const detailedVersionText = `EAsyAnon AutoAudit <br/>Version: ${buildInfo.version}<br/>Build: ${buildInfo.buildNumber}`;

        templateFiles.forEach(templatePath => {
            try {
                let content = fs.readFileSync(templatePath, 'utf8');
                
                // Update version text
                const updatedContent = content.replace(
                    /<span>EAsyAnon AutoAudit\s*<br\/>Version:\s*[\d.]+(?:<br\/>Build:\s*[\w.]+)?<\/span>/gi,
                    `<span>${detailedVersionText}</span>`
                );

                if (updatedContent !== content) {
                    fs.writeFileSync(templatePath, updatedContent);
                    updatedCount++;
                    console.log(`✅ Updated version in ${path.basename(templatePath)}`);
                }
            } catch (error) {
                console.error(`❌ Error updating ${templatePath}:`, error);
            }
        });

        console.log(`📝 Updated version in ${updatedCount} template files`);
        return updatedCount;
    }

    /**
     * Full build process with version update
     */
    buildWithVersion(versionType = null) {
        console.log('🚀 Starting build with dynamic versioning...\n');

        // Increment version if requested
        if (versionType) {
            const newVersion = this.incrementVersion(versionType);
            console.log(`📈 Incrementing version (${versionType}): ${this.getCurrentVersion()} → ${newVersion}`);
            this.updatePackageVersion(newVersion);
        }

        // Generate and save build info
        const buildInfo = this.saveBuildInfo();
        if (!buildInfo) return false;

        console.log('\n📋 Build Information:');
        console.log(`   Version: ${buildInfo.version}`);
        console.log(`   Git Hash: ${buildInfo.gitHash}`);
        console.log(`   Git Branch: ${buildInfo.gitBranch}`);
        console.log(`   Build Number: ${buildInfo.buildNumber}`);
        console.log(`   Build Date: ${buildInfo.buildDate}`);

        // Update templates
        console.log('\n📄 Updating HTML templates...');
        this.updateTemplateVersions(buildInfo);

        console.log('\n✅ Dynamic versioning complete!');
        return true;
    }
}

// CLI Interface
if (require.main === module) {
    const versionManager = new VersionManager();
    const args = process.argv.slice(2);
    const command = args[0];
    const param = args[1];

    switch (command) {
        case 'current':
            console.log('Current version:', versionManager.getCurrentVersion());
            break;
        
        case 'increment':
            const type = param || 'patch';
            const newVersion = versionManager.incrementVersion(type);
            versionManager.updatePackageVersion(newVersion);
            console.log(`Version incremented to: ${newVersion}`);
            break;
        
        case 'build':
            versionManager.buildWithVersion(param);
            break;
        
        case 'info':
            console.log('Build Info:', JSON.stringify(versionManager.getBuildInfo(), null, 2));
            break;
        
        case 'update-templates':
            const buildInfo = versionManager.loadBuildInfo();
            versionManager.updateTemplateVersions(buildInfo);
            break;
        
        default:
            console.log('Version Manager Commands:');
            console.log('  current                    - Show current version');
            console.log('  increment [patch|minor|major] - Increment version');
            console.log('  build [patch|minor|major]  - Full build with versioning');
            console.log('  info                       - Show build information');
            console.log('  update-templates           - Update version in templates');
            break;
    }
}

module.exports = VersionManager;