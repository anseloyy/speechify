// Speechify - Main Application JavaScript

// Audio Context Unlock Function
// This helps with browsers that block autoplay until user interaction
(function unlockAudioContext() {
    // Create a function to unlock audio
    function unlockAudio() {
        console.log("Attempting to unlock audio context...");
        
        // Create a temporary audio context to unlock audio
        const tempContext = new (window.AudioContext || window.webkitAudioContext)();
        tempContext.resume().then(() => {
            console.log('Audio context unlocked successfully');
            
            // Play a silent sound to fully unlock audio in some browsers
            const silentSound = new Audio("data:audio/mp3;base64,SUQzBAAAAAABEVRYWFgAAAAtAAADY29tbWVudABCaWdTb3VuZEJhbmsuY29tIC8gTGFTb25vdGhlcXVlLm9yZwBURU5DAAAAHQAAA1N3aXRjaCBQbHVzIMKpIE5DSCBTb2Z0d2FyZQBUSVQyAAAABgAAAzIyMzUAVFNTRQAAAA8AAANMYXZmNTcuODMuMTAwAAAAAAAAAAAAAAD/80DEAAAAA0gAAAAATEFNRTMuMTAwVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/zQsRbAAADSAAAAABVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/zQMSkAAADSAAAAABVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV");
            silentSound.play().catch(e => console.log("Silent sound play attempted:", e));
        });
    }
    
    // Try to unlock audio on various user interactions
    document.addEventListener('click', unlockAudio, { once: true });
    document.addEventListener('touchstart', unlockAudio, { once: true });
    document.addEventListener('keydown', unlockAudio, { once: true });
    
    // Also try to unlock on DOMContentLoaded
    document.addEventListener('DOMContentLoaded', () => {
        // This will work in browsers that don't require user interaction
        unlockAudio();
        
        // Make sure any buttons that might play audio also trigger this
        const audioTriggerElements = document.querySelectorAll('button, select, .clickable');
        audioTriggerElements.forEach(el => {
            el.addEventListener('click', unlockAudio, { once: true });
        });
    });
})();

// Global variables
let isRecording = false;
let recognition = null;
let currentMode = 'translation'; // 'translation' or 'assistant'
let sourceLanguage = 'en';
let targetLanguage = 'tl';
let isOnline = true;
let isDarkMode = false;
let isPiMode = false;  // Flag indicating if running on Raspberry Pi with hardware controls

// User activity tracking
let userActivityTimeout;
const USER_IDLE_THRESHOLD = 60000; // 60 seconds of inactivity to consider idle
let isUserActive = false;

// DOM elements
const recordButton = document.getElementById('recordButton');
const recordingStatus = document.getElementById('recordingStatus');
const sourceLanguageSelect = document.getElementById('sourceLanguage');
const targetLanguageSelect = document.getElementById('targetLanguage');
const sourceText = document.getElementById('sourceText');
const resultText = document.getElementById('resultText');
const translationModeBtn = document.getElementById('translationMode');
const aiAssistantModeBtn = document.getElementById('aiAssistantMode');
const networkStatusElement = document.getElementById('networkStatus');
const systemStatusElement = document.getElementById('systemStatus');
const audioPlayer = document.getElementById('audioPlayer');
const darkModeToggle = document.getElementById('darkModeToggle');

// Debounce timer for input changes
let inputDebounceTimer = null;

// Add this to your existing app.js file or create it if it doesn't exist

// Fullscreen functionality
document.addEventListener('DOMContentLoaded', function() {
    const fullscreenButton = document.getElementById('fullscreenToggle');
    
    if (fullscreenButton) {
        fullscreenButton.addEventListener('click', toggleFullscreen);
    }
    
    // Update the button icon when fullscreen state changes
    document.addEventListener('fullscreenchange', updateFullscreenButtonIcon);
    document.addEventListener('webkitfullscreenchange', updateFullscreenButtonIcon);
    document.addEventListener('mozfullscreenchange', updateFullscreenButtonIcon);
    document.addEventListener('MSFullscreenChange', updateFullscreenButtonIcon);
});

function toggleFullscreen() {
    if (!document.fullscreenElement && 
        !document.mozFullScreenElement && 
        !document.webkitFullscreenElement && 
        !document.msFullscreenElement) {
        // Enter fullscreen
        if (document.documentElement.requestFullscreen) {
            document.documentElement.requestFullscreen();
        } else if (document.documentElement.msRequestFullscreen) {
            document.documentElement.msRequestFullscreen();
        } else if (document.documentElement.mozRequestFullScreen) {
            document.documentElement.mozRequestFullScreen();
        } else if (document.documentElement.webkitRequestFullscreen) {
            document.documentElement.webkitRequestFullscreen(Element.ALLOW_KEYBOARD_INPUT);
        }
    } else {
        // Exit fullscreen
        if (document.exitFullscreen) {
            document.exitFullscreen();
        } else if (document.msExitFullscreen) {
            document.msExitFullscreen();
        } else if (document.mozCancelFullScreen) {
            document.mozCancelFullScreen();
        } else if (document.webkitExitFullscreen) {
            document.webkitExitFullscreen();
        }
    }
}

function updateFullscreenButtonIcon() {
    const fullscreenButton = document.getElementById('fullscreenToggle');
    const icon = fullscreenButton.querySelector('i');
    
    if (document.fullscreenElement || 
        document.mozFullScreenElement || 
        document.webkitFullscreenElement || 
        document.msFullscreenElement) {
        // We are in fullscreen mode
        icon.classList.remove('fa-expand');
        icon.classList.add('fa-compress');
        fullscreenButton.classList.add('active');
    } else {
        // We are not in fullscreen mode
        icon.classList.remove('fa-compress');
        icon.classList.add('fa-expand');
        fullscreenButton.classList.remove('active');
    }
}

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    // Set up event listeners
    recordButton.addEventListener('click', toggleRecording);
    sourceLanguageSelect.addEventListener('change', handleSourceLanguageChange);
    targetLanguageSelect.addEventListener('change', handleTargetLanguageChange);
    translationModeBtn.addEventListener('click', () => setMode('translation'));
    aiAssistantModeBtn.addEventListener('click', () => setMode('assistant'));
    darkModeToggle.addEventListener('click', toggleDarkMode);
    
    // Add event listener for automatic processing when text changes
    sourceText.addEventListener('input', handleInputChange);
    
    // Initialize speech recognition
    initializeSpeechRecognition();
    
    // Initialize hardware event listeners
    initializeHardwareEvents();
    
    // Start periodic system status updates
    setInterval(updateSystemStatus, 5000);
    
    // Check for saved dark mode preference
    if (localStorage.getItem('darkMode') === 'true') {
        toggleDarkMode();
    }
    
    // Check if we're running in Pi mode
    checkPiMode();
    
    // Set up activity tracking
    setupActivityTracking();
    
    // Announce initial setup
    announceVoiceMessage('Welcome to Speechify. Ready to start.', sourceLanguage);
});

// Function to track user activity
function trackUserActivity() {
    // Clear any existing timeout
    if (userActivityTimeout) {
        clearTimeout(userActivityTimeout);
    }
    
    // Set user as active
    isUserActive = true;
    
    // Update the backend about user activity
    updateUserActivityStatus(true);
    
    // Set a new timeout to mark user as inactive after threshold
    userActivityTimeout = setTimeout(() => {
        isUserActive = false;
        updateUserActivityStatus(false);
    }, USER_IDLE_THRESHOLD);
}

// Function to notify backend about user activity status
function updateUserActivityStatus(isActive) {
    // For debugging
    console.log(`User is now ${isActive ? 'active' : 'inactive'}`);
    
    // Send activity status to backend
    fetch('/update_activity', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            is_active: isActive
        })
    })
    .then(response => response.json())
    .catch(error => {
        console.error('Error updating activity status:', error);
    });
}

// Attach activity listeners to relevant elements
function setupActivityTracking() {
    // Track keyboard activity
    document.addEventListener('keydown', trackUserActivity);
    
    // Track mouse/touch activity
    document.addEventListener('mousedown', trackUserActivity);
    document.addEventListener('touchstart', trackUserActivity);
    
    // Track specific UI interactions
    sourceText.addEventListener('input', trackUserActivity);
    sourceLanguageSelect.addEventListener('change', trackUserActivity);
    targetLanguageSelect.addEventListener('change', trackUserActivity);
    recordButton.addEventListener('click', trackUserActivity);
    translationModeBtn.addEventListener('click', trackUserActivity);
    aiAssistantModeBtn.addEventListener('click', trackUserActivity);
    
    // Initial tracking call
    trackUserActivity();
    
    console.log('User activity tracking initialized');
}

// Initialize hardware event listeners
function initializeHardwareEvents() {
    console.log('Setting up hardware event source');
    
    if (window.EventSource) {
        const eventSource = new EventSource('/hardware_events');
        
        eventSource.addEventListener('greeting', function(e) {
            try {
                const data = JSON.parse(e.data);
                handleGreeting(data);
            } catch (error) {
                console.error('Error processing greeting event:', error);
            }
        });
        
        eventSource.addEventListener('action', function(e) {
            try {
                const data = JSON.parse(e.data);
                handleHardwareAction(data);
            } catch (error) {
                console.error('Error processing action event:', error);
            }
        });
        
        eventSource.addEventListener('keepalive', function(e) {
            // Keep the connection alive, no action needed
            console.log('Keepalive received');
        });
        
        eventSource.addEventListener('error', function(e) {
            console.error('EventSource error:', e);
            
            // Try to reconnect if the connection was closed
            if (e.readyState === EventSource.CLOSED) {
                console.log('Connection was closed, attempting to reconnect...');
                setTimeout(() => {
                    // New event source will be created on reconnection
                    window.location.reload();
                }, 3000);
            }
        });
        
        console.log('Hardware event source setup complete');
    } else {
        console.warn('SSE not supported in this browser, hardware events will not work');
    }
}

// Check if we're running in Pi mode
function checkPiMode() {
    fetch('/pi_mode_status')
        .then(response => response.json())
        .then(data => {
            isPiMode = data.pi_mode;
            console.log('Running in Raspberry Pi mode:', isPiMode);
        })
        .catch(error => {
            console.error('Error checking Pi mode:', error);
            isPiMode = false;
        });
}

// Function to handle hardware action events
function handleHardwareAction(actionData) {
    console.log('Hardware action received:', actionData);
    
    // Process the action based on type
    if (actionData.action === 'cycle_source_language') {
        // Simulate a click on the source language dropdown
        cycleThroughLanguages(sourceLanguageSelect);
        console.log('Source language cycled via hardware button');
    } 
    else if (actionData.action === 'cycle_target_language') {
        // Simulate a click on the target language dropdown
        cycleThroughLanguages(targetLanguageSelect);
        console.log('Target language cycled via hardware button');
    }
    else if (actionData.action === 'toggle_microphone') {
        // Simulate a click on the microphone button
        toggleRecording();
        console.log('Microphone toggled via hardware button');
    }
    else if (actionData.action === 'toggle_mode') {
        // Toggle between translation and AI assistant modes
        if (currentMode === 'translation') {
            setMode('assistant');
        } else {
            setMode('translation');
        }
        console.log('Mode toggled via hardware button');
    }
}

// Function to handle greeting events
function handleGreeting(data) {
    console.log('Greeting received:', data);
    
    // Only show greeting if user is not actively using the app
    if (!isUserActive) {
        // Show notification
        showGreetingNotification(data.text, data.language);
        
        // Speak the greeting
        if (data.audio) {
            playAudio(data.audio);
        } else {
            speakText(data.text, data.language);
        }
    } else {
        console.log('User is active, skipping greeting');
    }
}

// Show greeting notification
function showGreetingNotification(greeting, language) {
    // Create a notification element
    const notification = document.createElement('div');
    notification.className = 'greeting-notification';
    notification.textContent = greeting;
    
    // Add it to the top of the page
    document.body.prepend(notification);
    
    // Remove it after 5 seconds
    setTimeout(() => {
        notification.classList.add('fade-out');
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 500);
    }, 5000);
}

// Helper function to cycle through languages
function cycleThroughLanguages(selectElement) {
    // Get current index
    const currentIndex = selectElement.selectedIndex;
    // Get number of options
    const optionsCount = selectElement.options.length;
    // Calculate next index (wrap around if needed)
    const nextIndex = (currentIndex + 1) % optionsCount;
    
    // Set the new selection
    selectElement.selectedIndex = nextIndex;
    
    // Trigger the change event
    const event = new Event('change');
    selectElement.dispatchEvent(event);
}

// Initialize speech recognition
function initializeSpeechRecognition() {
    // Check if browser supports speech recognition
    window.SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!window.SpeechRecognition) {
        alert('Your browser does not support speech recognition. Please try Chrome or Edge.');
        return;
    }
    
    // Create speech recognition instance
    recognition = new window.SpeechRecognition();
    
    // Configure recognition
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    
    // Set up event handlers
    recognition.onresult = handleRecognitionResult;
    recognition.onerror = handleRecognitionError;
    recognition.onend = handleRecognitionEnd;
    
    console.log('Speech recognition initialized');
}

// Handle speech recognition result
function handleRecognitionResult(event) {
    const result = event.results[0][0];
    const transcript = result.transcript;
    const confidence = result.confidence;
    
    console.log(`Transcript: ${transcript}, Confidence: ${confidence}`);
    
    // Update text area with recognized text
    sourceText.value = transcript;
    
    // Process the text based on current mode
    if (currentMode === 'translation') {
        translateText(transcript);
    } else {
        processWithAI(transcript);
    }
}

// Handle speech recognition error
function handleRecognitionError(event) {
    console.error('Speech recognition error:', event.error);
    recordingStatus.textContent = `Error: ${event.error}`;
    stopRecording();
}

// Handle speech recognition end
function handleRecognitionEnd() {
    if (isRecording) {
        stopRecording();
    }
}

// Toggle recording state
function toggleRecording() {
    if (!recognition && window.SpeechRecognition) {
        // Try to initialize if not done yet
        initializeSpeechRecognition();
    }
    
    if (!recognition) {
        alert('Speech recognition is not available. Please try a different browser.');
        return;
    }
    
    if (isRecording) {
        stopRecording();
    } else {
        startRecording();
    }
}

// Start recording audio
function startRecording() {
    // Set language for recognition
    recognition.lang = getLanguageCode(sourceLanguage);
    
    // Start recognition
    recognition.start();
    isRecording = true;
    
    // Update UI
    recordButton.classList.add('recording');
    recordingStatus.textContent = 'Listening...';
    
    // Provide feedback
    playBeepSound(true); // Start beep
}

// Stop recording audio
function stopRecording() {
    if (recognition) {
        // Stop recognition
        recognition.stop();
    }
    isRecording = false;
    
    // Update UI
    recordButton.classList.remove('recording');
    recordingStatus.textContent = 'Ready';
    
    // Provide feedback
    playBeepSound(false); // End beep
}

// Translate the text
async function translateText(text) {
    if (!text) return;
    
    try {
        resultText.value = 'Translating...';
        
        // Log translation request for debugging
        console.log(`Sending translation request: 
            Text: ${text}
            Source: ${sourceLanguage}
            Target: ${targetLanguage}`);
        
        const response = await fetch('/translate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                source_language: sourceLanguage,
                target_language: targetLanguage
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('Translation response:', data);
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Update network status based on response
        updateNetworkStatus(data.isOnline);
        
        // Display translated text
        resultText.value = data.translated_text;
        
        // Read aloud the translation
        speakText(data.translated_text, targetLanguage);
        
    } catch (error) {
        console.error('Translation error:', error);
        resultText.value = 'Translation error: ' + error.message;
    }
}

// Process text with AI assistant
async function processWithMultilingualAI(text) {
    if (!text) return;
    
    try {
        resultText.value = 'Processing with multilingual AI...';
        
        // Send request to our new multilingual assistant endpoint
        const response = await fetch('/multilingual_assistant', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                source_language: sourceLanguage
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Update network status based on response
        updateNetworkStatus(data.isOnline);
        
        // For debugging, you can log the translation process
        console.log('Original input:', data.original_input);
        console.log('English translation:', data.english_input);
        console.log('English response:', data.english_response);
        console.log('Translated response:', data.translated_response);
        
        // Display the final translated response
        resultText.value = data.translated_response;
        
        // Read aloud the translated response in the original language
        speakText(data.translated_response, data.response_language);
        
    } catch (error) {
        console.error('Multilingual AI processing error:', error);
        resultText.value = 'Multilingual AI processing error: ' + error.message;
    }
}

// Now modify the processWithAI function to use the multilingual workflow for non-English languages
async function processWithAI(text) {
    if (!text) return;
    
    // If the source language is English, use the regular AI assistant
    // Otherwise use the multilingual workflow
    if (sourceLanguage === 'en') {
        try {
            resultText.value = 'Processing with AI...';
            
            // Send request to AI assistant endpoint
            const response = await fetch('/ai_assistant', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    text: text,
                    language: sourceLanguage
                })
            });
            
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Display AI response
            resultText.value = data.response;
            
            // Read aloud the AI response
            speakText(data.response, sourceLanguage);
            
        } catch (error) {
            console.error('AI processing error:', error);
            resultText.value = 'AI processing error: ' + error.message;
        }
    } else {
        // For non-English languages, use the multilingual workflow
        await processWithMultilingualAI(text);
    }
}

// New function to stop all audio playback
function stopAllAudio() {
    // Cancel any Web Speech API speech
    window.speechSynthesis.cancel();
    
    // Stop any audio being played via the audio element
    audioPlayer.pause();
    audioPlayer.currentTime = 0;
    
    // Also clear any base64 audio that might be playing
    const tempAudios = document.querySelectorAll('audio[data-temp="true"]');
    tempAudios.forEach(audio => {
        audio.pause();
        if (audio.parentNode) {
            audio.parentNode.removeChild(audio);
        }
    });
}

// Speak text using Web Speech API with fallback options
function speakText(text, language) {
    if (!text) return;
    
    // Check if browser supports speech synthesis
    if (!window.speechSynthesis) {
        console.error('Speech synthesis not supported in this browser');
        return;
    }
    
    try {
        // First, ensure audio is unlocked
        if (window.AudioContext || window.webkitAudioContext) {
            const unlockContext = new (window.AudioContext || window.webkitAudioContext)();
            unlockContext.resume().catch(e => console.error('Audio context resume error:', e));
        }
        
        // Stop any current speech
        window.speechSynthesis.cancel();
        
        // Create utterance
        const utterance = new SpeechSynthesisUtterance(text);
        
        // Set language based on our language codes
        const langMapping = {
            'en': 'en-US',
            'tl': 'fil-PH',
            'ko': 'ko-KR'
        };
        
        utterance.lang = langMapping[language] || 'en-US';
        
        // Optional parameters
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.volume = 1.0;
        
        // Add event handlers for better error detection
        utterance.onerror = (event) => {
            console.error('Speech synthesis error:', event);
            
            // Try with server TTS API as fallback
            tryServerTTS(text, language);
        };
        
        // Speak the text
        console.log(`Speaking in ${utterance.lang}: ${text}`);
        
        // Use a Promise to check if speech synthesis works
        const speakPromise = new Promise((resolve, reject) => {
            utterance.onend = resolve;
            utterance.onerror = reject;
            window.speechSynthesis.speak(utterance);
            
            // Safety timeout - if speech doesn't start within 1 second, try alternative
            setTimeout(() => {
                if (window.speechSynthesis.speaking === false) {
                    reject(new Error('Speech synthesis did not start'));
                }
            }, 1000);
        });
        
        speakPromise.catch(error => {
            console.warn('Speech synthesis failed, trying server TTS:', error);
            tryServerTTS(text, language);
        });
        
    } catch (error) {
        console.error('TTS error:', error);
        // Try with server TTS API as fallback
        tryServerTTS(text, language);
    }
}

// Try server-side TTS as a fallback
async function tryServerTTS(text, language) {
    try {
        console.log('Trying server-side TTS fallback');
        const response = await fetch('/tts', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                language: language
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.audio) {
            // Play the audio using the audio element
            playAudio(data.audio);
        } else {
            console.error('No audio data received from server');
        }
    } catch (error) {
        console.error('Server TTS fallback error:', error);
    }
}

// Announce voice message for UI changes
function announceVoiceMessage(message, language) {
    // Stop any currently playing audio
    stopAllAudio();
    
    // Use the speech synthesis function
    speakText(message, language);
}

// Play audio from URL or base64 data
function playAudio(audioData) {
    try {
        // If it's a base64 string, convert to audio source
        if (typeof audioData === 'string' && audioData.length > 100) {
            // For base64 data, create a new Audio element each time
            const tempAudio = new Audio();
            tempAudio.src = 'data:audio/mp3;base64,' + audioData;
            
            // Set up error handling
            tempAudio.onerror = function(error) {
                console.error("Audio playback error:", error);
                // Try alternative method for mobile browsers
                tryAlternativePlayback(audioData);
            };
            
            // Use the Promise API for better error detection
            const playPromise = tempAudio.play();
            if (playPromise !== undefined) {
                playPromise.catch(error => {
                    console.error("Audio play promise rejected:", error);
                    tryAlternativePlayback(audioData);
                });
            }
            
            // Also update the main player in case the alternative method is needed
            audioPlayer.src = tempAudio.src;
        } else if (typeof audioData === 'string') {
            // Likely a URL
            audioPlayer.src = audioData;
            audioPlayer.play().catch(err => {
                console.error('Audio playback error:', err);
                // No alternative needed for URLs, they usually work
            });
        }
    } catch (err) {
        console.error('Error in playAudio:', err);
    }
}

// Alternative playback method for mobile browsers
function tryAlternativePlayback(audioData) {
    try {
        console.log("Trying alternative audio playback method");
        
        // Create a temporary audio element and add to DOM
        // This helps with some mobile browsers
        const tempAudio = document.createElement('audio');
        tempAudio.setAttribute('controls', 'true'); // Add controls for debugging
        tempAudio.setAttribute('data-temp', 'true'); // Mark as temporary for cleanup
        tempAudio.style.position = 'absolute';
        tempAudio.style.bottom = '0';
        tempAudio.style.left = '0';
        tempAudio.style.zIndex = '1000';
        tempAudio.style.opacity = '0.2'; // Almost invisible but still there
        
        // Set source
        tempAudio.src = 'data:audio/mp3;base64,' + audioData;
        
        // Add to document body
        document.body.appendChild(tempAudio);
        
        // Play and remove after completion
        tempAudio.play()
            .then(() => {
                console.log("Alternative playback successful");
                // Remove after playing (plus a small delay)
                tempAudio.onended = function() {
                    setTimeout(() => {
                        if (tempAudio.parentNode) {
                            document.body.removeChild(tempAudio);
                        }
                    }, 500);
                };
            })
            .catch(err => {
                console.error("Alternative playback failed:", err);
                // Remove element if play fails
                if (tempAudio.parentNode) {
                    document.body.removeChild(tempAudio);
                }
            });
    } catch (err) {
        console.error("Error in alternative playback:", err);
    }
}

// Play beep sound for recording feedback
function playBeepSound(isStart) {
    // Create audio context
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    // Set frequency based on type of beep
    if (isStart) {
        oscillator.frequency.value = 1000; // Higher pitch for start
    } else {
        oscillator.frequency.value = 800; // Lower pitch for stop
    }
    
    // Configure and start
    gainNode.gain.value = 0.1;
    oscillator.start();
    
    // Stop after short duration
    setTimeout(() => {
        oscillator.stop();
    }, 100);
}

// Handle source language change
function handleSourceLanguageChange() {
    const newLanguage = sourceLanguageSelect.value;
    
    // Stop any currently playing speech
    window.speechSynthesis.cancel();
    
    // Clear source text
    sourceText.value = '';
    resultText.value = '';
    
    // Announce language change
    const languageName = sourceLanguageSelect.options[sourceLanguageSelect.selectedIndex].text;
    announceVoiceMessage(`Source language changed to ${languageName}`, newLanguage);
    
    sourceLanguage = newLanguage;
}

// Handle target language change
function handleTargetLanguageChange() {
    const newLanguage = targetLanguageSelect.value;
    
    // Stop any currently playing speech
    window.speechSynthesis.cancel();
    
    // Clear source text
    sourceText.value = '';
    resultText.value = '';
    
    // Announce language change
    const languageName = targetLanguageSelect.options[targetLanguageSelect.selectedIndex].text;
    announceVoiceMessage(`Target language changed to ${languageName}`, newLanguage);
    
    targetLanguage = newLanguage;
}

// Handle input changes with debounce to avoid excessive API calls
function handleInputChange() {
    // Clear any existing timer
    if (inputDebounceTimer) {
        clearTimeout(inputDebounceTimer);
    }
    
    // Set a new timer to process after user stops typing
    inputDebounceTimer = setTimeout(() => {
        const text = sourceText.value.trim();
        if (text) {
            // Process based on current mode
            if (currentMode === 'translation') {
                translateText(text);
            } else {
                processWithAI(text);
            }
        }
    }, 800); // Wait 800ms after typing stops
}

// Set the current mode (translation or assistant)
function setMode(mode) {
    // Stop any currently playing speech
    window.speechSynthesis.cancel();
    
    // Clear the source text
    sourceText.value = '';
    resultText.value = '';
    
    currentMode = mode;
    
    // Update UI
    if (mode === 'translation') {
        translationModeBtn.classList.add('btn-primary');
        translationModeBtn.classList.remove('btn-secondary');
        aiAssistantModeBtn.classList.add('btn-secondary');
        aiAssistantModeBtn.classList.remove('btn-primary');
        targetLanguageSelect.disabled = false;
        
        // Announce mode change
        announceVoiceMessage('Translation mode activated', sourceLanguage);
        
    } else {
        translationModeBtn.classList.add('btn-secondary');
        translationModeBtn.classList.remove('btn-primary');
        aiAssistantModeBtn.classList.add('btn-primary');
        aiAssistantModeBtn.classList.remove('btn-secondary');
        targetLanguageSelect.disabled = true;
        
        // Announce mode change
        announceVoiceMessage('AI assistant mode activated', sourceLanguage);
    }
}

// Update system status display
async function updateSystemStatus() {
    try {
        const response = await fetch('/system_status');
        const data = await response.json();
        
        if (data.error) {
            console.error('System status error:', data.error);
            return;
        }
        
        // Update status display
        systemStatusElement.textContent = `CPU: ${data.cpu}% Mem: ${data.memory}%`;
        
        // Update network status
        updateNetworkStatus(data.isOnline);
        
    } catch (error) {
        console.error('Error fetching system status:', error);
    }
}

// Update network status indicator
function updateNetworkStatus(online) {
    isOnline = online;
    
    if (online) {
        networkStatusElement.textContent = 'Online';
        networkStatusElement.className = 'online';
    } else {
        networkStatusElement.textContent = 'Offline';
        networkStatusElement.className = 'offline';
    }
}

// Helper function to get the correct language code for STT
function getLanguageCode(langKey) {
    const languageCodes = {
        'en': 'en-US',
        'tl': 'fil-PH',
        'ko': 'ko-KR'
    };
    
    return languageCodes[langKey] || 'en-US';
}

// Toggle dark mode
function toggleDarkMode() {
    isDarkMode = !isDarkMode;
    
    // Toggle dark mode class on body
    document.body.classList.toggle('dark-mode', isDarkMode);
    
    // Update the icon
    if (isDarkMode) {
        darkModeToggle.innerHTML = '<i class="fas fa-sun"></i>';
        darkModeToggle.classList.remove('btn-light');
        darkModeToggle.classList.add('btn-dark');
        
        // Announce mode change
        announceVoiceMessage('Dark mode enabled', sourceLanguage);
    } else {
        darkModeToggle.innerHTML = '<i class="fas fa-moon"></i>';
        darkModeToggle.classList.remove('btn-dark');
        darkModeToggle.classList.add('btn-light');
        
        // Announce mode change
        announceVoiceMessage('Light mode enabled', sourceLanguage);
    }
    
    // Save preference to localStorage
    localStorage.setItem('darkMode', isDarkMode);
}
