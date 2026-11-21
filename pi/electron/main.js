// Lamp-AI screen: full-screen kiosk window showing the brain's local web UI.
const { app, BrowserWindow, session } = require('electron');

const URL = process.env.LAMP_UI_URL || 'http://127.0.0.1:8080/screen/?kiosk=1';
const WINDOWED = process.argv.includes('--windowed'); // for testing on a desktop

app.commandLine.appendSwitch('enable-wayland-ime');          // on-screen keyboard on Wayland
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
app.commandLine.appendSwitch('disable-pinch');
app.commandLine.appendSwitch('overscroll-history-navigation', '0');

function createWindow() {
  const win = new BrowserWindow({
    width: 800,
    height: 480,
    fullscreen: !WINDOWED,
    kiosk: !WINDOWED,
    frame: WINDOWED,
    autoHideMenuBar: true,
    backgroundColor: '#0b1020',
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true },
  });
  win.webContents.setVisualZoomLevelLimits(1, 1);

  const load = () => win.loadURL(URL).catch(() => setTimeout(load, 2000));
  win.webContents.on('did-fail-load', () => setTimeout(load, 2000));
  win.webContents.on('render-process-gone', () => setTimeout(load, 1000));
  // the brain may restart: reload when the page reports it lost the server for long
  load();
}

app.whenReady().then(() => {
  session.defaultSession.setPermissionRequestHandler((_wc, _perm, cb) => cb(false));
  createWindow();
});
app.on('window-all-closed', () => app.quit());
