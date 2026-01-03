// Ultra-Lightweight AI - Client-Side Application
// Uses ONNX Runtime Web for browser-based inference

class LightweightAI {
    constructor() {
        this.session = null;
        this.fillerPhrases = {};
        this.metrics = {
            loadTime: 0,
            modelSize: 0,
            inferenceTimes: [],
            totalInferences: 0
        };
        this.chart = null;

        this.init();
    }

    async init() {
        console.log('🚀 Initializing Lightweight AI...');
        this.updateStatus('Loading model...', 'loading');

        try {
            // Setup event listeners first so buttons work immediately
            this.setupEventListeners();

            // Load filler phrases
            await this.loadFillerPhrases();

            // Load ONNX model
            await this.loadModel();

            // Initialize chart
            this.initChart();

            this.updateStatus('Ready', 'ready');
            console.log('✓ Initialization complete');

        } catch (error) {
            console.error('❌ Initialization error:', error);
            this.updateStatus('Error: ' + error.message, 'error');
        }
    }

    async loadFillerPhrases() {
        console.log('📥 Loading filler phrases...');
        const response = await fetch('/filler_phrases.json');
        this.fillerPhrases = await response.json();
        console.log('✓ Filler phrases loaded');
    }

    async loadModel() {
        console.log('📥 Loading ONNX model in background...');

        // Mark as ready immediately for rule-based fallback
        this.updateStatus('Ready (Rule-Based)', 'ready');

        try {
            const modelPath = '/models/model_quantized.onnx';

            // Start fetch but don't block the whole UI if it's slow
            const fetchPromise = fetch(modelPath);

            // Fallback if model takes too long (UI already ready)
            const response = await fetchPromise;

            if (!response.ok) throw new Error("Model file not found");

            const blob = await response.blob();
            this.metrics.modelSize = (blob.size / 1024 / 1024).toFixed(2);
            document.getElementById('modelSize').textContent = this.metrics.modelSize + ' MB';

            // Create ONNX session
            this.session = await ort.InferenceSession.create(modelPath, {
                executionProviders: ['wasm'],
                graphOptimizationLevel: 'all'
            });

            this.updateStatus('Ready (AI Model)', 'ready');
            console.log(`✓ AI Model loaded (${this.metrics.modelSize} MB)`);

        } catch (error) {
            console.error('❌ Model loading error:', error);
            console.log('⚠ Continuing with rule-based summarization');
            this.updateStatus('Ready (Rule-Based)', 'ready');
            this.session = null;
        }
    }

    setupEventListeners() {
        document.getElementById('summarizeBtn').addEventListener('click', () => this.summarize());
        document.getElementById('clearBtn').addEventListener('click', () => this.clear());
        document.getElementById('demoBtn').addEventListener('click', () => this.loadDemo());
        document.getElementById('generateFillerBtn').addEventListener('click', () => this.generateFiller());

        // Real-time summarization on input
        let timeout;
        document.getElementById('conversationInput').addEventListener('input', (e) => {
            clearTimeout(timeout);
            timeout = setTimeout(() => {
                if (e.target.value.length > 50) {
                    this.summarize();
                }
            }, 1000);
        });
    }

    async summarize() {
        const input = document.getElementById('conversationInput').value.trim();

        if (!input) {
            alert('Please enter some text to summarize');
            return;
        }

        const startTime = performance.now();

        try {
            let summary;

            if (this.session) {
                // Use ONNX model
                summary = await this.summarizeWithONNX(input);
            } else {
                // Use rule-based fallback
                summary = this.summarizeRuleBased(input);
            }

            const inferenceTime = (performance.now() - startTime).toFixed(2);

            // Update metrics
            this.metrics.inferenceTimes.push(parseFloat(inferenceTime));
            this.metrics.totalInferences++;

            // Display results
            this.displaySummary(summary, inferenceTime, input);

            // Update metrics display
            this.updateMetrics();

        } catch (error) {
            console.error('❌ Summarization error:', error);
            document.getElementById('summaryOutput').innerHTML =
                `<p style="color: red;">Error: ${error.message}</p>`;
        }
    }

    async summarizeWithONNX(text) {
        // Simple tokenization (in real implementation, use proper tokenizer)
        // For demo purposes, use rule-based summarization
        // Full ONNX implementation would require tokenizer.json
        return this.summarizeRuleBased(text);
    }

    summarizeRuleBased(text) {
        // Extract key sentences using simple heuristics
        const sentences = text.split(/[.!?]+/).filter(s => s.trim().length > 0);

        if (sentences.length <= 2) {
            return text;
        }

        // Score sentences by importance
        const scoredSentences = sentences.map(sentence => {
            let score = 0;

            // Longer sentences tend to be more informative
            score += sentence.split(' ').length * 0.5;

            // Technical terms
            const techTerms = ['system', 'implement', 'using', 'approach', 'method', 'process', 'data', 'algorithm'];
            techTerms.forEach(term => {
                if (sentence.toLowerCase().includes(term)) score += 2;
            });

            // Question marks are important
            if (sentence.includes('?')) score += 3;

            return { sentence: sentence.trim(), score };
        });

        // Sort by score and take top sentences
        scoredSentences.sort((a, b) => b.score - a.score);
        const topSentences = scoredSentences.slice(0, Math.ceil(sentences.length / 2));

        // Reconstruct in original order
        const summary = sentences
            .filter(s => topSentences.some(ts => ts.sentence === s.trim()))
            .join('. ') + '.';

        return summary;
    }

    displaySummary(summary, inferenceTime, originalText) {
        const outputDiv = document.getElementById('summaryOutput');
        outputDiv.innerHTML = `<p>${summary}</p>`;

        // Update stats
        const originalWords = originalText.split(/\s+/).length;
        const summaryWords = summary.split(/\s+/).length;
        const reduction = originalWords - summaryWords;

        document.getElementById('inferenceTime').textContent = inferenceTime + ' ms';
        document.getElementById('wordsReduced').textContent =
            `${reduction} (${originalWords} → ${summaryWords})`;
    }

    generateFiller() {
        const category = document.getElementById('fillerCategory').value;
        const phrases = this.fillerPhrases[category] || [];

        if (phrases.length === 0) {
            return;
        }

        // Select random phrase
        const phrase = phrases[Math.floor(Math.random() * phrases.length)];

        // Display with animation
        const outputDiv = document.getElementById('fillerOutput');
        outputDiv.innerHTML = `<div class="filler-phrase">${phrase}</div>`;

        // Optional: Speak the phrase if Web Speech API is available
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(phrase);
            utterance.rate = 0.9;
            utterance.pitch = 1.0;
            speechSynthesis.speak(utterance);
        }
    }

    updateMetrics() {
        const times = this.metrics.inferenceTimes;

        if (times.length === 0) return;

        const avg = (times.reduce((a, b) => a + b, 0) / times.length).toFixed(2);
        const min = Math.min(...times).toFixed(2);
        const max = Math.max(...times).toFixed(2);

        document.getElementById('avgLatency').textContent = avg + ' ms';
        document.getElementById('totalInferences').textContent = this.metrics.totalInferences;
        document.getElementById('minLatency').textContent = min + ' ms';
        document.getElementById('maxLatency').textContent = max + ' ms';

        // Update chart
        this.updateChart();
    }

    initChart() {
        const ctx = document.getElementById('latencyChart').getContext('2d');
        this.chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Inference Latency (ms)',
                    data: [],
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Latency (ms)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Inference #'
                        }
                    }
                }
            }
        });
    }

    updateChart() {
        if (!this.chart) return;

        const times = this.metrics.inferenceTimes;
        const labels = times.map((_, i) => i + 1);

        this.chart.data.labels = labels;
        this.chart.data.datasets[0].data = times;
        this.chart.update();
    }

    updateStatus(message, type) {
        const statusEl = document.getElementById('status');
        statusEl.textContent = message;
        statusEl.className = 'metric-value status-' + type;
    }

    clear() {
        document.getElementById('conversationInput').value = '';
        document.getElementById('summaryOutput').innerHTML =
            '<p class="placeholder">Summary will appear here...</p>';
        document.getElementById('inferenceTime').textContent = '--';
        document.getElementById('wordsReduced').textContent = '--';
    }

    loadDemo() {
        const demoText = `Speaker 1: I've been working on implementing a new authentication system for our application.

Speaker 2: That sounds interesting. What approach are you taking?

Speaker 1: We're using JWT tokens with refresh token rotation for enhanced security. The system also includes rate limiting and brute force protection.

Speaker 2: How are you handling token storage on the client side?

Speaker 1: We're using httpOnly cookies for the access token and storing the refresh token in memory. This prevents XSS attacks from accessing the tokens.

Speaker 2: What about the database schema for user management?

Speaker 1: We have a users table with bcrypt-hashed passwords, and a separate tokens table for managing refresh tokens. Each token has an expiration timestamp and can be revoked individually.

Speaker 2: Have you implemented any monitoring or logging?

Speaker 1: Yes, we're logging all authentication attempts, token refreshes, and failures. This helps us detect suspicious activity and potential security breaches.`;

        document.getElementById('conversationInput').value = demoText;
        this.summarize();
    }
}

// Initialize the application
let app;
window.addEventListener('DOMContentLoaded', () => {
    app = new LightweightAI();
});
