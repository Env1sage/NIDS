const socket = io();

socket.on('connect', function() {
    console.log('Socket.IO connected');
});

socket.on('alert', function(data) {
    const logMessages = document.getElementById('logMessages');
    const alertMessage = document.createElement('li');
    alertMessage.textContent = data.message;
    alertMessage.style.color = 'red';  // Highlight alert messages
    logMessages.appendChild(alertMessage);
});

socket.on('log', function(data) {
    const logMessages = document.getElementById('logMessages');
    const logMessage = document.createElement('li');
    logMessage.textContent = data.message;
    logMessages.appendChild(logMessage);
});

socket.on('disconnect', function() {
    console.log('Socket.IO disconnected');
});
