// NavIgator
console.log('navigator.js loaded');

application.goToStart = function(event) {
    window.location.href = '/';
}

application.goToLoad = function(event) {
    window.location.href = '/load';
}

application.goToConfig = function(event) {
    window.location.href = '/config';
}

application.goToCalculate = function(event) {
    document.getElementById("loadingModal").style.display = "block";            // Show loading popup
    window.location.href = "/calculate";
}

application.goToPersonalDetails = function(event) {
    window.location.href = '/personal_details';
}

application.goToUpload = function(event) {
    window.location.href = '/upload_confirmation';
}

application.goToUploadProcess = function(event) {
    window.location.href = '/upload_process';
}

application.goToUploadFinish = function(event) {
    window.location.href = '/upload_complete';
}

application.goToHelp = function(event) {
    //window.location.href = 'https://www.easyanon.de/en/team-contact/';
    window.location.href = '/help';
}

application.goToImprint = function(event) {
    window.location.href = '/imprint';
}

application.goToPrivacyPolicy = function(event) {
    window.location.href = '/privacy';
}

application.goBack = function(event) {
    window.history.back();
}