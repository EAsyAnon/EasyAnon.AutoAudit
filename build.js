const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

console.log('Building Python executable...');
execSync('python build_python.py', { stdio: 'inherit' });

console.log('Building Electron app...');
execSync('npm run build', { stdio: 'inherit' });

console.log('Build complete!');