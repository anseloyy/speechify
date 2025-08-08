// Recorder.js - Web Audio Recording Polyfill

(function(window) {
    // Polyfill window.MediaRecorder if not available
    if (!window.MediaRecorder) {
        console.log('Polyfilling MediaRecorder API');
        window.MediaRecorder = PolyfillMediaRecorder;
        
        // Define states
        window.MediaRecorder.state = {
            INACTIVE: 'inactive',
            RECORDING: 'recording',
            PAUSED: 'paused'
        };
    }
    
    // Custom MediaRecorder polyfill that uses Web Audio API
    function PolyfillMediaRecorder(stream, options) {
        const self = this;
        
        // Properties
        this.stream = stream;
        this.state = 'inactive';
        this.mimeType = options && options.mimeType ? options.mimeType : 'audio/webm';
        this.audioBitsPerSecond = options && options.audioBitsPerSecond ? options.audioBitsPerSecond : 128000;
        
        // Event callback arrays
        this._callbacks = {
            'dataavailable': [],
            'error': [],
            'pause': [],
            'resume': [],
            'start': [],
            'stop': []
        };
        
        // Web Audio components
        this._audioContext = null;
        this._sourceNode = null;
        this._processorNode = null;
        this._destinationNode = null;
        this._recordedChunks = [];
        this._recordingLength = 0;
        
        // Initialize
        this._initialize();
    }
    
    // Prototype methods
    PolyfillMediaRecorder.prototype = {
        // Initialize Web Audio API components
        _initialize: function() {
            this._audioContext = new (window.AudioContext || window.webkitAudioContext)();
            this._sourceNode = this._audioContext.createMediaStreamSource(this.stream);
            this._recordedChunks = [];
            this._recordingLength = 0;
        },
        
        // Start recording
        start: function() {
            if (this.state !== 'inactive') {
                throw new Error('MediaRecorder is not in inactive state');
            }
            
            // Create processor node for recording
            const bufferSize = 4096;
            this._processorNode = this._audioContext.createScriptProcessor(bufferSize, 2, 2);
            
            this._processorNode.onaudioprocess = (e) => {
                if (this.state === 'recording') {
                    // Get audio data from input channel
                    const leftChannel = e.inputBuffer.getChannelData(0);
                    const rightChannel = e.inputBuffer.getChannelData(1);
                    
                    // Clone the data to prevent modifications
                    const leftChannelData = new Float32Array(leftChannel);
                    const rightChannelData = new Float32Array(rightChannel);
                    
                    // Add audio data to recorded chunks
                    this._recordedChunks.push([leftChannelData, rightChannelData]);
                    this._recordingLength += bufferSize;
                }
            };
            
            // Connect nodes
            this._sourceNode.connect(this._processorNode);
            this._processorNode.connect(this._audioContext.destination);
            
            // Set state to recording
            this.state = 'recording';
            
            // Fire start event
            this._fireEvent('start');
        },
        
        // Stop recording
        stop: function() {
            if (this.state === 'inactive') {
                throw new Error('MediaRecorder is not recording');
            }
            
            // Set state to inactive
            this.state = 'inactive';
            
            // Disconnect nodes
            if (this._processorNode) {
                this._sourceNode.disconnect(this._processorNode);
                this._processorNode.disconnect(this._audioContext.destination);
                this._processorNode = null;
            }
            
            // Create final blob
            this._createDataBlob();
            
            // Fire stop event
            this._fireEvent('stop');
        },
        
        // Pause recording
        pause: function() {
            if (this.state !== 'recording') {
                throw new Error('MediaRecorder is not recording');
            }
            
            this.state = 'paused';
            this._fireEvent('pause');
        },
        
        // Resume recording
        resume: function() {
            if (this.state !== 'paused') {
                throw new Error('MediaRecorder is not paused');
            }
            
            this.state = 'recording';
            this._fireEvent('resume');
        },
        
        // Create data blob and dispatch dataavailable event
        _createDataBlob: function() {
            // If no data, create empty blob
            if (this._recordedChunks.length === 0) {
                const emptyBlob = new Blob([], { type: this.mimeType });
                this._fireEvent('dataavailable', new Event('dataavailable', { data: emptyBlob }));
                return;
            }
            
            // Create interleaved audio data
            const interleaved = new Float32Array(this._recordingLength * 2);
            let offset = 0;
            
            for (let i = 0; i < this._recordedChunks.length; i++) {
                const leftChannel = this._recordedChunks[i][0];
                const rightChannel = this._recordedChunks[i][1];
                
                // Interleave left and right channels
                for (let j = 0; j < leftChannel.length; j++) {
                    interleaved[offset++] = leftChannel[j];
                    interleaved[offset++] = rightChannel[j];
                }
            }
            
            // Convert to 16-bit PCM
            const pcmData = this._convertToWavFormat(interleaved);
            
            // Create blob
            const blob = new Blob([pcmData], { type: 'audio/webm' });
            
            // Fire dataavailable event
            const event = new Event('dataavailable');
            event.data = blob;
            this._fireEvent('dataavailable', event);
            
            // Clear recorded chunks
            this._recordedChunks = [];
            this._recordingLength = 0;
        },
        
        // Convert float audio data to WAV format
        _convertToWavFormat: function(audioData) {
            const dataLength = audioData.length * 2; // 16-bit samples
            const buffer = new ArrayBuffer(44 + dataLength); // WAV header + data
            const view = new DataView(buffer);
            
            // Write WAV header
            this._writeWavHeader(view, dataLength);
            
            // Write audio data
            this._writeAudioData(view, audioData);
            
            return buffer;
        },
        
        // Write WAV header to DataView
        _writeWavHeader: function(view, dataLength) {
            // "RIFF" identifier
            this._writeString(view, 0, 'RIFF');
            // File length minus RIFF identifier length and file description length
            view.setUint32(4, 36 + dataLength, true);
            // "WAVE" file type
            this._writeString(view, 8, 'WAVE');
            // "fmt " chunk identifier
            this._writeString(view, 12, 'fmt ');
            // Chunk length
            view.setUint32(16, 16, true);
            // Sample format (1 is PCM)
            view.setUint16(20, 1, true);
            // Channel count
            view.setUint16(22, 2, true);
            // Sample rate
            view.setUint32(24, this._audioContext.sampleRate, true);
            // Byte rate (sample rate * block align)
            view.setUint32(28, this._audioContext.sampleRate * 4, true);
            // Block align (channel count * bytes per sample)
            view.setUint16(32, 4, true);
            // Bits per sample
            view.setUint16(34, 16, true);
            // "data" chunk identifier
            this._writeString(view, 36, 'data');
            // Chunk length
            view.setUint32(40, dataLength, true);
        },
        
        // Write audio data to DataView
        _writeAudioData: function(view, audioData) {
            let offset = 44;
            for (let i = 0; i < audioData.length; i++, offset += 2) {
                // Convert float to 16-bit PCM
                const s = Math.max(-1, Math.min(1, audioData[i]));
                const val = s < 0 ? s * 0x8000 : s * 0x7FFF;
                view.setInt16(offset, val, true);
            }
        },
        
        // Write string to DataView
        _writeString: function(view, offset, string) {
            for (let i = 0; i < string.length; i++) {
                view.setUint8(offset + i, string.charCodeAt(i));
            }
        },
        
        // Fire event with data
        _fireEvent: function(eventName, eventData) {
            if (!this._callbacks[eventName]) return;
            
            const event = eventData || new Event(eventName);
            
            this._callbacks[eventName].forEach(callback => {
                callback(event);
            });
        },
        
        // Add event listener
        addEventListener: function(eventName, callback) {
            if (this._callbacks[eventName]) {
                this._callbacks[eventName].push(callback);
            }
        },
        
        // Remove event listener
        removeEventListener: function(eventName, callback) {
            if (this._callbacks[eventName]) {
                this._callbacks[eventName] = this._callbacks[eventName].filter(
                    cb => cb !== callback
                );
            }
        }
    };

})(window);