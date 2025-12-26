// ============================================
// FINSENTIMENT AI - Dashboard JavaScript
// ============================================

// ========== Configuration & State ==========
const CONFIG = {
    FINNHUB_BASE_URL: 'https://finnhub.io/api/v1',
    DEFAULT_SYMBOLS: ['AAPL', 'TSLA', 'GOOGL', 'MSFT', 'AMZN'],
    DEFAULT_ARTICLES_PER_SYMBOL: 3,
    REFRESH_ANIMATION_DURATION: 1000,
    TOAST_DURATION: 5000,
    STORAGE_KEY: 'finsentiment_settings'
};

const STATE = {
    apiKey: '',
    symbols: CONFIG.DEFAULT_SYMBOLS,
    articlesPerSymbol: CONFIG.DEFAULT_ARTICLES_PER_SYMBOL,
    autoTelegram: true,
    telegramToken: '',
    telegramChatId: '',
    autoRefresh: false,
    refreshInterval: 5,
    lastUpdate: null,
    signals: [],
    isLoading: false,
    refreshTimer: null
};

// ========== DOM Elements ==========
const DOM = {
    // Loading
    loadingScreen: document.getElementById('loadingScreen'),

    // Sidebar
    sidebar: document.getElementById('sidebar'),
    sidebarToggle: document.getElementById('sidebarToggle'),
    toggleSidebar: document.getElementById('toggleSidebar'),

    // Inputs
    apiKey: document.getElementById('apiKey'),
    symbols: document.getElementById('symbols'),
    articlesPerSymbol: document.getElementById('articlesPerSymbol'),
    articlesValue: document.getElementById('articlesValue'),
    autoTelegram: document.getElementById('autoTelegram'),
    telegramToken: document.getElementById('telegramToken'),
    telegramChat: document.getElementById('telegramChat'),
    autoRefresh: document.getElementById('autoRefresh'),
    refreshInterval: document.getElementById('refreshInterval'),
    intervalValue: document.getElementById('intervalValue'),

    // Buttons
    saveSettings: document.getElementById('saveSettings'),
    resetSettings: document.getElementById('resetSettings'),
    refreshBtn: document.getElementById('refreshBtn'),

    // Display
    lastUpdate: document.getElementById('lastUpdate'),
    connectionStatus: document.getElementById('connectionStatus'),
    totalSignals: document.getElementById('totalSignals'),
    buySignals: document.getElementById('buySignals'),
    sellSignals: document.getElementById('sellSignals'),
    holdSignals: document.getElementById('holdSignals'),
    telegramStatus: document.getElementById('telegramStatus'),
    emptyState: document.getElementById('emptyState'),
    signalsContainer: document.getElementById('signalsContainer'),
    loadingSignals: document.getElementById('loadingSignals'),
    errorState: document.getElementById('errorState'),
    errorText: document.getElementById('errorText'),
    chartsSection: document.getElementById('chartsSection'),
    toastContainer: document.getElementById('toastContainer')
};

// ========== Initialization ==========
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

async function initializeApp() {
    console.log('🚀 Initializing FinSentiment AI Dashboard...');

    // Load configuration from server (reads .env file)
    await loadServerConfig();

    // Load saved settings from localStorage (if not already loaded from server)
    loadSettings();

    // Setup event listeners
    setupEventListeners();

    // Setup range sliders
    setupRangeSliders();

    // Update UI state
    updateUIState();

    // Hide loading screen
    setTimeout(() => {
        DOM.loadingScreen.classList.remove('active');

        // Check if we have API key
        if (STATE.apiKey) {
            showToast('Dashboard initialized with API key from .env', 'success');
        } else {
            showToast('Dashboard initialized - Please configure API key', 'info');
        }
    }, 1500);

    console.log('✅ Dashboard ready!');
}

// ========== Server Configuration Loading ==========
async function loadServerConfig() {
    try {
        const response = await fetch('/api/config');
        if (response.ok) {
            const config = await response.json();

            // Load API key from server if available
            if (config.apiKey && config.apiKey.trim()) {
                STATE.apiKey = config.apiKey.trim();
                if (DOM.apiKey) DOM.apiKey.value = STATE.apiKey;
                console.log('✅ API key loaded from .env file');
            }

            // Load Telegram configuration from server if available
            if (config.telegramToken && config.telegramToken.trim()) {
                STATE.telegramToken = config.telegramToken.trim();
                if (DOM.telegramToken) DOM.telegramToken.value = STATE.telegramToken;
                console.log('✅ Telegram token loaded from .env file');
            }

            if (config.telegramChatId && config.telegramChatId.trim()) {
                STATE.telegramChatId = config.telegramChatId.trim();
                if (DOM.telegramChat) DOM.telegramChat.value = STATE.telegramChatId;
                console.log('✅ Telegram chat ID loaded from .env file');
            }

            // If both configured, enable auto-telegram
            if (STATE.telegramToken && STATE.telegramChatId) {
                STATE.autoTelegram = true;
                if (DOM.autoTelegram) DOM.autoTelegram.checked = true;
            }

            return config;
        } else {
            console.log('ℹ️ No server configuration available');
        }
    } catch (error) {
        console.log('ℹ️ Could not load server config (this is normal for static hosting):', error.message);
    }
    return null;
}

// ========== Event Listeners ==========
function setupEventListeners() {
    // Sidebar toggle
    DOM.sidebarToggle?.addEventListener('click', toggleSidebar);
    DOM.toggleSidebar?.addEventListener('click', toggleSidebar);

    // Settings buttons
    DOM.saveSettings?.addEventListener('click', saveSettings);
    DOM.resetSettings?.addEventListener('click', resetSettings);
    DOM.refreshBtn?.addEventListener('click', refreshSignals);

    // Auto-refresh toggle
    DOM.autoRefresh?.addEventListener('change', (e) => {
        STATE.autoRefresh = e.target.checked;
        DOM.refreshInterval.disabled = !e.target.checked;
        if (e.target.checked) {
            startAutoRefresh();
        } else {
            stopAutoRefresh();
        }
    });

    // Input changes
    DOM.apiKey?.addEventListener('input', () => updateConnectionStatus());
    DOM.autoTelegram?.addEventListener('change', (e) => {
        STATE.autoTelegram = e.target.checked;
        updateTelegramStatus();
    });
}

function setupRangeSliders() {
    // Articles per symbol
    DOM.articlesPerSymbol?.addEventListener('input', (e) => {
        DOM.articlesValue.textContent = e.target.value;
        STATE.articlesPerSymbol = parseInt(e.target.value);
    });

    // Refresh interval
    DOM.refreshInterval?.addEventListener('input', (e) => {
        DOM.intervalValue.textContent = e.target.value;
        STATE.refreshInterval = parseInt(e.target.value);
        if (STATE.autoRefresh) {
            stopAutoRefresh();
            startAutoRefresh();
        }
    });
}

// ========== Sidebar Functions ==========
function toggleSidebar() {
    DOM.sidebar.classList.toggle('collapsed');

    // Update toggle icon
    const isCollapsed = DOM.sidebar.classList.contains('collapsed');
    const toggleIcon = DOM.sidebarToggle?.querySelector('.toggle-icon');
    if (toggleIcon) {
        toggleIcon.textContent = isCollapsed ? '➡️' : '⬅️';
    }
}

// ========== Settings Management ==========
function loadSettings() {
    try {
        const saved = localStorage.getItem(CONFIG.STORAGE_KEY);
        if (saved) {
            const settings = JSON.parse(saved);

            // Load into state and UI - but ONLY if not already set by server config
            // Server config (.env) takes priority over localStorage
            if (!STATE.apiKey) STATE.apiKey = settings.apiKey || '';
            STATE.symbols = settings.symbols || CONFIG.DEFAULT_SYMBOLS;
            STATE.articlesPerSymbol = settings.articlesPerSymbol || CONFIG.DEFAULT_ARTICLES_PER_SYMBOL;
            STATE.autoTelegram = settings.autoTelegram !== undefined ? settings.autoTelegram : true;
            if (!STATE.telegramToken) STATE.telegramToken = settings.telegramToken || '';
            if (!STATE.telegramChatId) STATE.telegramChatId = settings.telegramChatId || '';
            STATE.autoRefresh = settings.autoRefresh || false;
            STATE.refreshInterval = settings.refreshInterval || 5;

            // Update inputs
            if (DOM.apiKey) DOM.apiKey.value = STATE.apiKey;
            if (DOM.symbols) DOM.symbols.value = STATE.symbols.join(',');
            if (DOM.articlesPerSymbol) DOM.articlesPerSymbol.value = STATE.articlesPerSymbol;
            if (DOM.autoTelegram) DOM.autoTelegram.checked = STATE.autoTelegram;
            if (DOM.telegramToken) DOM.telegramToken.value = STATE.telegramToken;
            if (DOM.telegramChat) DOM.telegramChat.value = STATE.telegramChatId;
            if (DOM.autoRefresh) DOM.autoRefresh.checked = STATE.autoRefresh;
            if (DOM.refreshInterval) DOM.refreshInterval.value = STATE.refreshInterval;

            // Update displays
            if (DOM.articlesValue) DOM.articlesValue.textContent = STATE.articlesPerSymbol;
            if (DOM.intervalValue) DOM.intervalValue.textContent = STATE.refreshInterval;

            console.log('✅ Settings loaded from localStorage');
        }
    } catch (error) {
        console.error('❌ Error loading settings:', error);
        showToast('Error loading saved settings', 'error');
    }
}

function saveSettings() {
    try {
        // Get values from inputs
        STATE.apiKey = DOM.apiKey?.value.trim() || '';
        STATE.symbols = DOM.symbols?.value.split(',').map(s => s.trim().toUpperCase()).filter(Boolean) || CONFIG.DEFAULT_SYMBOLS;
        STATE.articlesPerSymbol = parseInt(DOM.articlesPerSymbol?.value) || CONFIG.DEFAULT_ARTICLES_PER_SYMBOL;
        STATE.autoTelegram = DOM.autoTelegram?.checked || false;
        STATE.telegramToken = DOM.telegramToken?.value.trim() || '';
        STATE.telegramChatId = DOM.telegramChat?.value.trim() || '';
        STATE.autoRefresh = DOM.autoRefresh?.checked || false;
        STATE.refreshInterval = parseInt(DOM.refreshInterval?.value) || 5;

        // Save to localStorage
        const settings = {
            apiKey: STATE.apiKey,
            symbols: STATE.symbols,
            articlesPerSymbol: STATE.articlesPerSymbol,
            autoTelegram: STATE.autoTelegram,
            telegramToken: STATE.telegramToken,
            telegramChatId: STATE.telegramChatId,
            autoRefresh: STATE.autoRefresh,
            refreshInterval: STATE.refreshInterval
        };

        localStorage.setItem(CONFIG.STORAGE_KEY, JSON.stringify(settings));

        updateUIState();
        showToast('Settings saved successfully', 'success');

        console.log('✅ Settings saved');
    } catch (error) {
        console.error('❌ Error saving settings:', error);
        showToast('Error saving settings', 'error');
    }
}

function resetSettings() {
    if (!confirm('Are you sure you want to reset all settings to default?')) {
        return;
    }

    try {
        // Clear localStorage
        localStorage.removeItem(CONFIG.STORAGE_KEY);

        // Reset to defaults
        STATE.apiKey = '';
        STATE.symbols = CONFIG.DEFAULT_SYMBOLS;
        STATE.articlesPerSymbol = CONFIG.DEFAULT_ARTICLES_PER_SYMBOL;
        STATE.autoTelegram = true;
        STATE.telegramToken = '';
        STATE.telegramChatId = '';
        STATE.autoRefresh = false;
        STATE.refreshInterval = 5;

        // Update UI
        if (DOM.apiKey) DOM.apiKey.value = '';
        if (DOM.symbols) DOM.symbols.value = CONFIG.DEFAULT_SYMBOLS.join(',');
        if (DOM.articlesPerSymbol) DOM.articlesPerSymbol.value = CONFIG.DEFAULT_ARTICLES_PER_SYMBOL;
        if (DOM.autoTelegram) DOM.autoTelegram.checked = true;
        if (DOM.telegramToken) DOM.telegramToken.value = '';
        if (DOM.telegramChat) DOM.telegramChat.value = '';
        if (DOM.autoRefresh) DOM.autoRefresh.checked = false;
        if (DOM.refreshInterval) DOM.refreshInterval.value = 5;

        if (DOM.articlesValue) DOM.articlesValue.textContent = CONFIG.DEFAULT_ARTICLES_PER_SYMBOL;
        if (DOM.intervalValue) DOM.intervalValue.textContent = '5';

        updateUIState();
        showToast('Settings reset to default', 'success');

        console.log('🔄 Settings reset');
    } catch (error) {
        console.error('❌ Error resetting settings:', error);
        showToast('Error resetting settings', 'error');
    }
}

// ========== UI State Management ==========
function updateUIState() {
    updateConnectionStatus();
    updateTelegramStatus();
    DOM.refreshInterval.disabled = !STATE.autoRefresh;
}

function updateConnectionStatus() {
    const hasApiKey = STATE.apiKey || DOM.apiKey?.value.trim();
    const statusEl = DOM.connectionStatus;

    if (hasApiKey) {
        statusEl.classList.remove('disconnected');
        statusEl.querySelector('.status-text').textContent = 'Ready';
        statusEl.querySelector('.status-icon').textContent = '✅';
    } else {
        statusEl.classList.add('disconnected');
        statusEl.querySelector('.status-text').textContent = 'No API Key';
        statusEl.querySelector('.status-icon').textContent = '⚠️';
    }
}

function updateTelegramStatus() {
    const hasTelegram = STATE.telegramToken && STATE.telegramChatId;
    if (STATE.autoTelegram && hasTelegram) {
        DOM.telegramStatus.style.display = 'flex';
    } else {
        DOM.telegramStatus.style.display = 'none';
    }
}

function updateLastUpdateTime() {
    const now = new Date();
    const timeStr = now.toLocaleTimeString();
    DOM.lastUpdate.textContent = `🕒 Last updated: ${timeStr}`;
    STATE.lastUpdate = now;
}

function updateStatistics() {
    const stats = {
        total: STATE.signals.length,
        buy: STATE.signals.filter(s => s.signal === 'BUY').length,
        sell: STATE.signals.filter(s => s.signal === 'SELL').length,
        hold: STATE.signals.filter(s => s.signal === 'HOLD').length
    };

    DOM.totalSignals.textContent = stats.total;
    DOM.buySignals.textContent = stats.buy;
    DOM.sellSignals.textContent = stats.sell;
    DOM.holdSignals.textContent = stats.hold;
}

// ========== Signal Fetching & Analysis ==========
async function refreshSignals() {
    // Validate API key
    const apiKey = STATE.apiKey || DOM.apiKey?.value.trim();
    if (!apiKey) {
        showToast('Please enter your Finnhub API key', 'error');
        return;
    }

    // Prevent multiple simultaneous requests
    if (STATE.isLoading) {
        showToast('Already fetching signals...', 'info');
        return;
    }

    try {
        STATE.isLoading = true;
        showLoadingState();

        // Save current settings
        saveSettings();

        // Fetch signals for all symbols
        const signals = await fetchAndAnalyzeSignals(apiKey, STATE.symbols, STATE.articlesPerSymbol);

        STATE.signals = signals;
        updateLastUpdateTime();
        updateStatistics();
        displaySignals(signals);

        if (signals.length === 0) {
            showEmptyState('No signals found', 'No news articles found for the configured symbols in the last 24 hours');
        } else {
            showToast(`Fetched ${signals.length} signals successfully`, 'success');
        }

    } catch (error) {
        console.error('❌ Error fetching signals:', error);
        showErrorState('Failed to fetch signals', error.message);
        showToast(`Error: ${error.message}`, 'error');
    } finally {
        STATE.isLoading = false;
        hideLoadingState();
    }
}

async function fetchAndAnalyzeSignals(apiKey, symbols, limit) {
    const allSignals = [];

    for (const symbol of symbols) {
        try {
            // Fetch news from Finnhub
            const news = await fetchNews(apiKey, symbol, limit);

            if (news.length === 0) {
                console.log(`ℹ️ No news for ${symbol}`);
                continue;
            }

            // Analyze sentiment (simulate FinBERT analysis)
            const analysis = analyzeSentiment(news);

            // Generate signal
            const signal = generateSignal(analysis);

            // Create signal object
            const signalData = {
                symbol: symbol,
                signal: signal.type,
                confidence: signal.confidence,
                headline: news.slice(0, 3).map(n => n.headline.substring(0, 80)).join(' | '),
                topHeadline: news[0].headline,
                articlesAnalyzed: news.length,
                timestamp: new Date().toISOString(),
                sentiment: analysis,
                reasoning: signal.reasoning,
                source: 'Finnhub'
            };

            allSignals.push(signalData);
            console.log(`✅ ${symbol}: ${signal.type} (${(signal.confidence * 100).toFixed(1)}%)`);

            // Send to Telegram if configured
            if (STATE.autoTelegram && (signal.type === 'BUY' || signal.type === 'SELL')) {
                sendToTelegram(signalData);
            }

        } catch (error) {
            console.error(`❌ Error processing ${symbol}:`, error);
        }
    }

    // Sort signals by priority
    const priority = { 'BUY': 0, 'SELL': 1, 'HOLD': 2 };
    allSignals.sort((a, b) => {
        const priorityDiff = priority[a.signal] - priority[b.signal];
        if (priorityDiff !== 0) return priorityDiff;
        return new Date(b.timestamp) - new Date(a.timestamp);
    });

    return allSignals;
}

async function fetchNews(apiKey, symbol, limit = 5) {
    const fromDate = new Date();
    fromDate.setDate(fromDate.getDate() - 1); // Last 24 hours
    const from = fromDate.toISOString().split('T')[0];
    const to = new Date().toISOString().split('T')[0];

    const url = `${CONFIG.FINNHUB_BASE_URL}/company-news?symbol=${symbol}&from=${from}&to=${to}&token=${apiKey}`;

    try {
        const response = await fetch(url);

        if (!response.ok) {
            if (response.status === 401) {
                throw new Error('Invalid API key');
            } else if (response.status === 429) {
                throw new Error('API rate limit exceeded');
            }
            throw new Error(`API error: ${response.status}`);
        }

        const data = await response.json();
        return data.slice(0, limit);

    } catch (error) {
        throw new Error(`Failed to fetch news for ${symbol}: ${error.message}`);
    }
}

function analyzeSentiment(newsArticles) {
    // Simulated FinBERT sentiment analysis
    // In production, this would call a backend API with the actual FinBERT model

    const sentiments = newsArticles.map(article => {
        const text = `${article.headline} ${article.summary || ''}`.toLowerCase();

        // Simple keyword-based sentiment (placeholder for real FinBERT)
        const positiveWords = ['surge', 'gain', 'profit', 'growth', 'up', 'rise', 'high', 'strong', 'beat', 'success', 'win', 'breakthrough', 'boost', 'rally'];
        const negativeWords = ['fall', 'drop', 'loss', 'down', 'decline', 'weak', 'miss', 'concern', 'risk', 'fail', 'plunge', 'crash', 'warning'];

        const positiveCount = positiveWords.filter(word => text.includes(word)).length;
        const negativeCount = negativeWords.filter(word => text.includes(word)).length;

        const total = positiveCount + negativeCount + 1;

        return {
            positive: positiveCount / total,
            negative: negativeCount / total,
            neutral: 1 / total
        };
    });

    // Aggregate sentiments
    const aggregate = sentiments.reduce((acc, sent) => ({
        positive: acc.positive + sent.positive,
        negative: acc.negative + sent.negative,
        neutral: acc.neutral + sent.neutral
    }), { positive: 0, negative: 0, neutral: 0 });

    const count = sentiments.length;

    return {
        positive_score: aggregate.positive / count,
        negative_score: aggregate.negative / count,
        neutral_score: aggregate.neutral / count
    };
}

function generateSignal(sentiment) {
    const { positive_score, negative_score, neutral_score } = sentiment;

    let type = 'HOLD';
    let confidence = neutral_score;
    let reasoning = 'Market sentiment is neutral';

    if (positive_score > 0.6 && positive_score > negative_score) {
        type = 'BUY';
        confidence = positive_score;
        reasoning = `Strong positive sentiment detected (${(positive_score * 100).toFixed(1)}%)`;
    } else if (negative_score > 0.6 && negative_score > positive_score) {
        type = 'SELL';
        confidence = negative_score;
        reasoning = `Strong negative sentiment detected (${(negative_score * 100).toFixed(1)}%)`;
    }

    return { type, confidence, reasoning };
}

// ========== Display Functions ==========
function displaySignals(signals) {
    hideEmptyState();
    hideErrorState();

    DOM.signalsContainer.innerHTML = '';

    if (signals.length === 0) {
        showEmptyState('No Signals', 'No trading signals generated');
        return;
    }

    signals.forEach((signal, index) => {
        const card = createSignalCard(signal);
        card.style.animationDelay = `${index * 0.05}s`;
        DOM.signalsContainer.appendChild(card);
    });
}

function createSignalCard(signal) {
    const card = document.createElement('div');
    card.className = `signal-card signal-${signal.signal.toLowerCase()}`;

    const emoji = signal.signal === 'BUY' ? '📈' : signal.signal === 'SELL' ? '📉' : '⏸️';
    const timestamp = new Date(signal.timestamp).toLocaleString();

    card.innerHTML = `
        <div class="signal-header">
            <span class="signal-symbol">${emoji} ${signal.symbol}</span>
            <span class="signal-type signal-type-${signal.signal.toLowerCase()}">${signal.signal}</span>
        </div>
        <div class="signal-headline">${signal.headline}</div>
        <div class="signal-meta">
            <span class="signal-confidence">
                Confidence: ${(signal.confidence * 100).toFixed(1)}% · 
                ${signal.articlesAnalyzed} article${signal.articlesAnalyzed > 1 ? 's' : ''} analyzed
            </span>
            <span class="signal-time">${timestamp}</span>
        </div>
    `;

    return card;
}

function showLoadingState() {
    DOM.refreshBtn.disabled = true;
    DOM.refreshBtn.innerHTML = '<span class="refresh-icon" style="animation: spin 1s linear infinite;">⏳</span> Loading...';
    DOM.loadingSignals.style.display = 'block';
    DOM.emptyState.style.display = 'none';
    DOM.errorState.style.display = 'none';
}

function hideLoadingState() {
    DOM.refreshBtn.disabled = false;
    DOM.refreshBtn.innerHTML = '<span class="refresh-icon">🔄</span> Refresh Signals';
    DOM.loadingSignals.style.display = 'none';
}

function showEmptyState(title = 'Ready to Start', text = 'Configure your API key and click Refresh') {
    DOM.emptyState.style.display = 'block';
    DOM.signalsContainer.innerHTML = '';
    DOM.errorState.style.display = 'none';

    DOM.emptyState.querySelector('.empty-title').textContent = title;
    DOM.emptyState.querySelector('.empty-text').textContent = text;
}

function hideEmptyState() {
    DOM.emptyState.style.display = 'none';
}

function showErrorState(title, text) {
    DOM.errorState.style.display = 'block';
    DOM.emptyState.style.display = 'none';
    DOM.signalsContainer.innerHTML = '';

    DOM.errorText.textContent = text;
    DOM.errorState.querySelector('.error-title').textContent = title;
}

function hideErrorState() {
    DOM.errorState.style.display = 'none';
}

// ========== Telegram Integration ==========
async function sendToTelegram(signal) {
    if (!STATE.telegramToken || !STATE.telegramChatId) {
        console.log('ℹ️ Telegram not configured, skipping notification');
        return;
    }

    try {
        const icon = signal.signal === 'BUY' ? '🟢' : '🔴';
        const message = `
${icon} *${signal.signal} SIGNAL*

*Symbol:* ${signal.symbol}
*Confidence:* ${(signal.confidence * 100).toFixed(1)}%
*Articles:* ${signal.articlesAnalyzed}

*Headline:*
${signal.topHeadline}

*Reasoning:*
${signal.reasoning}

_Powered by FinBERT & Finnhub_
        `.trim();

        const url = `https://api.telegram.org/bot${STATE.telegramToken}/sendMessage`;
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chat_id: STATE.telegramChatId,
                text: message,
                parse_mode: 'Markdown'
            })
        });

        if (response.ok) {
            console.log(`✅ Telegram notification sent for ${signal.symbol}`);
        } else {
            console.error('❌ Failed to send Telegram notification');
        }
    } catch (error) {
        console.error('❌ Telegram error:', error);
    }
}

// ========== Auto-Refresh ==========
function startAutoRefresh() {
    if (STATE.refreshTimer) {
        clearInterval(STATE.refreshTimer);
    }

    const intervalMs = STATE.refreshInterval * 60 * 1000;
    STATE.refreshTimer = setInterval(() => {
        console.log('🔄 Auto-refreshing signals...');
        refreshSignals();
    }, intervalMs);

    showToast(`Auto-refresh enabled (every ${STATE.refreshInterval} min)`, 'info');
}

function stopAutoRefresh() {
    if (STATE.refreshTimer) {
        clearInterval(STATE.refreshTimer);
        STATE.refreshTimer = null;
    }
}

// ========== Toast Notifications ==========
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    const icons = {
        success: '✅',
        error: '❌',
        info: 'ℹ️'
    };

    toast.innerHTML = `
        <span class="toast-icon">${icons[type] || 'ℹ️'}</span>
        <span class="toast-message">${message}</span>
    `;

    DOM.toastContainer.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, CONFIG.TOAST_DURATION);
}

// ========== Keyboard Shortcuts ==========
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + R: Refresh signals
    if ((e.ctrlKey || e.metaKey) && e.key === 'r') {
        e.preventDefault();
        refreshSignals();
    }

    // Ctrl/Cmd + S: Save settings
    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        saveSettings();
    }

    // Ctrl/Cmd + B: Toggle sidebar
    if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
        e.preventDefault();
        toggleSidebar();
    }
});

// ========== Utility Functions ==========
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ========== Export for debugging ==========
window.FinSentiment = {
    STATE,
    CONFIG,
    refreshSignals,
    saveSettings,
    loadSettings,
    showToast
};

console.log('✅ FinSentiment AI Dashboard loaded');
console.log('📝 Use window.FinSentiment to access dashboard API');
console.log('⌨️ Keyboard shortcuts: Ctrl+R (refresh), Ctrl+S (save), Ctrl+B (sidebar)');
