/**
 * Main Electron process for EAsyAnon AutoAudit desktop application.
 *
 * This module manages the Electron application lifecycle, Flask backend server,
 * and browser window creation. It handles server startup, health checking,
 * window management, and cleanup of server processes on shutdown.
 */

const { app, BrowserWindow, ipcMain } = require('electron');
const { spawn, exec } = require('child_process');
const path = require('path');
const http = require('http');
const fs = require('fs');

// Global references to prevent garbage collection
let mainWindow;
let flaskServer;
const FLASK_PORT = 8000;  // Production port for Waitress server (dev uses 5000)

/**
 * Check if the Flask server is running and accessible.
 * Retries every 500ms until the server responds successfully.
 *
 * @param {string} url - The Flask server URL to check
 * @param {Function} callback - Function to call when server is ready
 */
function checkFlaskServer(url, callback) {
    http.get(url, () => callback(true))
        .on('error', () => setTimeout(() => checkFlaskServer(url, callback), 500));
}

/**
 * Start the Flask backend server using Waitress WSGI server.
 *
 * In production (packaged app):
 * - Uses PyInstaller-built executable (flask-server.exe on Windows)
 * - Executable located in process.resourcesPath/python
 *
 * In development:
 * - Uses system Python to run wsgi.py directly
 * - Working directory is the project root
 */
function startFlaskServer() {
    console.log('Starting Flask server with Waitress...');

    let flaskExe;
    let workingDir;

    if (app.isPackaged) {
        // Production - packaged app uses PyInstaller executable
        if (process.platform === 'win32') {
            flaskExe = path.join(process.resourcesPath, 'python', 'flask-server.exe');
        } else {
            flaskExe = path.join(process.resourcesPath, 'python', 'flask-server');
        }
        workingDir = path.join(process.resourcesPath, 'python');
    } else {
        // Development - use Python directly with wsgi.py
        flaskExe = 'python';
        workingDir = __dirname;
    }

    console.log(`Flask executable: ${flaskExe}`);
    console.log(`Working directory: ${workingDir}`);

    // Verify executable exists in packaged mode to prevent silent failures
    if (app.isPackaged && !fs.existsSync(flaskExe)) {
        console.error(`Flask executable not found at: ${flaskExe}`);
        return;
    }

    // In production, executable runs directly; in dev, pass wsgi.py as argument
    const args = app.isPackaged ? [] : ['wsgi.py'];

    // Spawn the Flask server process with port configuration
    flaskServer = spawn(flaskExe, args, {
        cwd: workingDir,
        stdio: ['pipe', 'pipe', 'pipe'],  // Capture all output streams
        env: { ...process.env, PORT: FLASK_PORT.toString() }
    });

    // Log Flask server output for debugging
    flaskServer.stdout.on('data', (data) => {
        console.log(`Flask stdout: ${data}`);
    });

    // Log Flask server errors
    flaskServer.stderr.on('data', (data) => {
        console.error(`Flask stderr: ${data}`);
    });

    // Log when Flask server process exits
    flaskServer.on('close', (code) => {
        console.log(`Flask server exited with code ${code}`);
    });

    // Log Flask server startup errors
    flaskServer.on('error', (error) => {
        console.error(`Failed to start Flask server: ${error}`);
    });
}

/**
 * Create the main Electron browser window.
 *
 * This function:
 * 1. Starts the Flask server
 * 2. Waits for Flask to be ready (health check with retries)
 * 3. Creates a frameless browser window
 * 4. Loads the Flask application URL
 * 5. Sets up IPC handlers for window controls (minimize, maximize, close)
 */
function createWindow() {
    startFlaskServer();

    // Wait for Flask server to be ready before creating window
    checkFlaskServer(`http://127.0.0.1:${FLASK_PORT}`, () => {
        console.log('Flask server is ready, creating Electron window...');

        // Get primary display dimensions
        const { screen } = require('electron');
        const primaryDisplay = screen.getPrimaryDisplay();
        const { width: screenWidth, height: screenHeight } = primaryDisplay.workAreaSize;

        // Calculate window size to maintain 16:9 aspect ratio of the design (1920x1080)
        const designAspectRatio = 1920 / 1080;
        const screenAspectRatio = screenWidth / screenHeight;

        let windowWidth, windowHeight;
        if (screenAspectRatio > designAspectRatio) {
            // Screen is wider than design - fit to height
            windowHeight = screenHeight;
            windowWidth = Math.round(windowHeight * designAspectRatio);
        } else {
            // Screen is taller than design - fit to width
            windowWidth = screenWidth;
            windowHeight = Math.round(windowWidth / designAspectRatio);
        }

        // Calculate zoom factor based on the window size
        // Reduce zoom slightly to prevent scrollbars from appearing
        const optimalZoom = (windowWidth / 1920) * 0.992
        ;

        console.log(`Screen: ${screenWidth}x${screenHeight}, Window: ${windowWidth}x${windowHeight}, Zoom: ${optimalZoom}`);

        // Create frameless window for custom title bar
        mainWindow = new BrowserWindow({
            width: windowWidth,
            height: windowHeight,
            frame: false,  // Remove default window frame for custom UI
            webPreferences: {
                nodeIntegration: true,      // Enable Node.js in renderer process
                contextIsolation: false,    // Allow renderer to access Node.js APIs
                zoomFactor: optimalZoom,    // Scale to fit screen
            },
        });

        // Load Flask application as the window content
        mainWindow.loadURL(`http://127.0.0.1:${FLASK_PORT}`);

        // Set zoom level after page loads to ensure proper scaling
        mainWindow.webContents.on('did-finish-load', () => {
            mainWindow.webContents.setZoomFactor(optimalZoom);
        });

        // Clean up Flask server when window closes
        mainWindow.on('closed', () => {
            mainWindow = null;
            killFlaskProcess().catch(err => console.error('Error during cleanup:', err));
        });

        // IPC handlers for custom window controls (used by frameless window)

        // Handle minimize button clicks from renderer
        ipcMain.on('minimize', () => {
            if (mainWindow) mainWindow.minimize();
        });

        // Handle maximize/restore button clicks from renderer
        ipcMain.on('maximize', () => {
            if (mainWindow) {
                if (mainWindow.isMaximized()) {
                    mainWindow.unmaximize();
                } else {
                    mainWindow.maximize();
                }
            }
        });

        // Handle close button clicks from renderer
        ipcMain.on('close', () => {
            if (mainWindow) mainWindow.close();
        });
    });
}

// Create window when Electron has finished initialization
app.on('ready', createWindow);

/**
 * Kill the Flask server process and any orphaned processes on port 8000.
 *
 * This function uses a two-pronged approach:
 * 1. Kill the spawned Flask process using its PID
 * 2. Kill any processes using port 8000 as fallback (handles orphaned processes)
 *
 * Platform-specific handling:
 * - Windows: Uses taskkill and PowerShell commands
 * - macOS/Linux: Uses SIGTERM/SIGKILL signals and lsof
 *
 * @returns {Promise} Resolves when all cleanup operations complete
 */
function killFlaskProcess() {
    return new Promise((resolve) => {
        console.log("Stopping Flask server...");

        const killPromises = [];

        // Kill the spawned Flask process first if it exists
        if (flaskServer && !flaskServer.killed) {
            const killMainProcess = new Promise((resolveMain) => {
                try {
                    if (process.platform === 'win32') {
                        // Windows: Use taskkill with /T flag to kill process tree
                        exec(`taskkill /pid ${flaskServer.pid} /T /F`, (error) => {
                            if (error) {
                                console.error(`Error killing Flask process: ${error}`);
                            } else {
                                console.log("Flask process killed successfully");
                            }
                            resolveMain();
                        });
                    } else {
                        // macOS/Linux: Send SIGTERM for graceful shutdown
                        flaskServer.kill('SIGTERM');
                        // After 2 seconds, force kill if still running
                        setTimeout(() => {
                            if (flaskServer && !flaskServer.killed) {
                                console.log("Force killing Flask server...");
                                flaskServer.kill('SIGKILL');
                            }
                            resolveMain();
                        }, 2000);
                    }
                } catch (error) {
                    console.error("Error stopping Flask server:", error);
                    resolveMain();
                }
            });
            killPromises.push(killMainProcess);
            flaskServer = null;
        }

        // Kill any process using port 8000 as fallback for orphaned processes
        const killPortProcess = new Promise((resolvePort) => {
            if (process.platform === 'win32') {
                // Windows: Find PIDs using port 8000 via netstat and kill them
                exec(`for /f "tokens=5" %a in ('netstat -aon ^| findstr :${FLASK_PORT}') do taskkill /f /pid %a`, (err, stdout, stderr) => {
                    if (err) {
                        console.log(`No processes found on port ${FLASK_PORT} or error occurred`);
                    } else {
                        console.log(`Killed processes on port ${FLASK_PORT}: ${stdout}`);
                    }

                    // Double-check with PowerShell command as backup
                    exec(`powershell "Get-NetTCPConnection -LocalPort ${FLASK_PORT} | Stop-Process -Id {$_.OwningProcess} -Force"`, (psErr) => {
                        if (psErr) {
                            console.log("PowerShell cleanup completed or no processes found");
                        } else {
                            console.log("PowerShell successfully killed processes on port 8000");
                        }
                        resolvePort();
                    });
                });
            } else {
                // macOS/Linux: Use lsof to find processes on port and kill them
                exec(`lsof -ti:${FLASK_PORT} | xargs kill -9`, (err, stdout) => {
                    if (err) {
                        console.log(`No processes found on port ${FLASK_PORT} or error occurred`);
                    } else {
                        console.log(`Killed processes on port ${FLASK_PORT}: ${stdout}`);
                    }
                    resolvePort();
                });
            }
        });
        killPromises.push(killPortProcess);

        // Wait for all kill operations to complete before resolving
        Promise.all(killPromises).then(() => {
            console.log("Flask server cleanup completed");
            resolve();
        });
    });
}

// Handle application quit event - ensure Flask server is killed before exiting
app.on('before-quit', (event) => {
    if (flaskServer) {
        event.preventDefault();  // Prevent quit until cleanup is done
        killFlaskProcess().then(() => {
            app.exit(0);
        }).catch(err => {
            console.error('Error during cleanup:', err);
            app.exit(0);  // Exit anyway to prevent hanging
        });
    }
});

// Handle all windows closed - kill Flask and quit app (except on macOS)
app.on('window-all-closed', () => {
    killFlaskProcess().then(() => {
        // On macOS, apps typically stay active until Cmd+Q
        if (process.platform !== 'darwin') {
            app.quit();
        }
    }).catch(err => {
        console.error('Error during cleanup:', err);
        if (process.platform !== 'darwin') {
            app.quit();
        }
    });
});

// Handle app activation (macOS) - recreate window if none exist
app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createWindow();
    }
});