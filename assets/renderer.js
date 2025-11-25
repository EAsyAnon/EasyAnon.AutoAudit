// renderer.js
console.log('loaded renderer.js')
const { ipcRenderer } = require('electron')

document.getElementById('Group_695').addEventListener('click', () => {
  ipcRenderer.send('minimize')
})

document.getElementById('Group_693').addEventListener('click', () => {
  ipcRenderer.send('maximize')
})

document.getElementById('Group_694').addEventListener('click', () => {
  ipcRenderer.send('close')
})

document.getElementById('Btn_Finish').addEventListener('click', () => {
  ipcRenderer.send('close')
})
