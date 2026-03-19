from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv
from research_api import MarketResearcher
from analysis_engine import AnalysisEngine
import os
import logging
from datetime import datetime

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Market Research Tool")

access_token = os.getenv("ML_ACCESS_TOKEN")
researcher = MarketResearcher(access_token)
analyzer = AnalysisEngine()

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Market Research Tool</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&display=swap" rel="stylesheet">
        <style>
            :root {
                --ml-yellow: #FFE600;
                --ml-yellow-hover: #FFD700;
                --ml-blue: #2D3277;
                --ml-blue-light: #3483FA;
                --ml-blue-pale: #EDF4FE;
                --ml-green: #00A650;
                --ml-green-pale: #E6F7EE;
                --ml-red: #F23D4F;
                --ml-red-pale: #FDE8EA;
                --ml-gray-50: #F7F7F7;
                --ml-gray-100: #EEEEEE;
                --ml-gray-200: #E0E0E0;
                --ml-gray-400: #999999;
                --ml-gray-600: #666666;
                --ml-gray-800: #333333;
                --ml-gray-900: #1A1A1A;
            }

            * { margin: 0; padding: 0; box-sizing: border-box; }

            body {
                font-family: 'DM Sans', -apple-system, sans-serif;
                background: var(--ml-gray-50);
                color: var(--ml-gray-900);
                -webkit-font-smoothing: antialiased;
            }

            /* --- HEADER --- */
            .header {
                background: var(--ml-yellow);
                padding: 0;
                position: sticky;
                top: 0;
                z-index: 100;
            }

            .header-inner {
                max-width: 1120px;
                margin: 0 auto;
                padding: 16px 24px;
                display: flex;
                align-items: center;
                gap: 24px;
            }

            .logo {
                display: flex;
                align-items: center;
                gap: 10px;
                text-decoration: none;
                flex-shrink: 0;
            }

            .logo-icon {
                width: 36px;
                height: 36px;
                background: var(--ml-blue);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .logo-icon svg { width: 20px; height: 20px; }

            .logo-text {
                font-size: 15px;
                font-weight: 600;
                color: var(--ml-gray-900);
                letter-spacing: -0.3px;
            }

            .logo-text span {
                font-weight: 400;
                color: var(--ml-gray-600);
            }

            /* --- SEARCH BAR (header) --- */
            .search-bar {
                flex: 1;
                max-width: 680px;
                position: relative;
            }

            .search-bar input {
                width: 100%;
                height: 44px;
                padding: 0 52px 0 18px;
                border: none;
                border-radius: 4px;
                font-size: 15px;
                font-family: inherit;
                color: var(--ml-gray-900);
                background: #fff;
                box-shadow: 0 1px 3px rgba(0,0,0,0.08);
                outline: none;
                transition: box-shadow 0.15s;
            }

            .search-bar input::placeholder { color: var(--ml-gray-400); }
            .search-bar input:focus { box-shadow: 0 1px 6px rgba(52,131,250,0.25); }

            .search-bar button {
                position: absolute;
                right: 0;
                top: 0;
                height: 44px;
                width: 48px;
                background: none;
                border: none;
                border-left: 1px solid var(--ml-gray-200);
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                color: var(--ml-gray-600);
                transition: color 0.15s;
            }

            .search-bar button:hover { color: var(--ml-blue-light); }
            .search-bar button svg { width: 20px; height: 20px; }

            .status-dot {
                width: 8px;
                height: 8px;
                border-radius: 50%;
                background: var(--ml-green);
                flex-shrink: 0;
                animation: pulse-dot 2s infinite;
            }

            @keyframes pulse-dot {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.4; }
            }

            /* --- MAIN CONTENT --- */
            .main {
                max-width: 1120px;
                margin: 0 auto;
                padding: 32px 24px 80px;
            }

            /* --- HERO (empty state) --- */
            .hero {
                text-align: center;
                padding: 80px 24px 60px;
            }

            .hero h2 {
                font-size: 28px;
                font-weight: 700;
                color: var(--ml-gray-900);
                letter-spacing: -0.5px;
                margin-bottom: 8px;
            }

            .hero p {
                font-size: 16px;
                color: var(--ml-gray-600);
                max-width: 480px;
                margin: 0 auto 32px;
                line-height: 1.5;
            }

            .hero-tags {
                display: flex;
                justify-content: center;
                gap: 8px;
                flex-wrap: wrap;
            }

            .hero-tag {
                padding: 8px 16px;
                background: #fff;
                border: 1px solid var(--ml-gray-200);
                border-radius: 20px;
                font-size: 13px;
                color: var(--ml-gray-600);
                cursor: pointer;
                transition: all 0.15s;
            }

            .hero-tag:hover {
                border-color: var(--ml-blue-light);
                color: var(--ml-blue-light);
                background: var(--ml-blue-pale);
            }

            /* --- LOADING --- */
            .loading {
                text-align: center;
                padding: 80px 24px;
            }

            .spinner {
                width: 40px;
                height: 40px;
                border: 3px solid var(--ml-gray-200);
                border-top-color: var(--ml-blue-light);
                border-radius: 50%;
                animation: spin 0.7s linear infinite;
                margin: 0 auto 20px;
            }

            @keyframes spin { to { transform: rotate(360deg); } }

            .loading p { color: var(--ml-gray-600); font-size: 14px; }
            .loading p:first-of-type { font-weight: 500; color: var(--ml-gray-800); font-size: 16px; }

            /* --- ERROR --- */
            .error-box {
                background: var(--ml-red-pale);
                border-left: 3px solid var(--ml-red);
                padding: 16px 20px;
                border-radius: 4px;
                margin-bottom: 24px;
            }

            .error-box strong { color: var(--ml-red); font-size: 14px; }
            .error-box p { color: var(--ml-gray-800); font-size: 13px; margin-top: 4px; }

            /* --- STAT CARDS --- */
            .stats-grid {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 16px;
                margin-bottom: 24px;
            }

            @media (max-width: 768px) { .stats-grid { grid-template-columns: repeat(2, 1fr); } }

            .stat-card {
                background: #fff;
                border-radius: 6px;
                padding: 20px;
                border: 1px solid var(--ml-gray-200);
            }

            .stat-card.highlight {
                background: var(--ml-green-pale);
                border-color: var(--ml-green);
            }

            .stat-label {
                font-size: 12px;
                font-weight: 500;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                color: var(--ml-gray-400);
                margin-bottom: 6px;
            }

            .stat-value {
                font-size: 26px;
                font-weight: 700;
                color: var(--ml-gray-900);
                letter-spacing: -0.5px;
            }

            .stat-card.highlight .stat-value { color: var(--ml-green); }

            /* --- SECTION --- */
            .section {
                background: #fff;
                border: 1px solid var(--ml-gray-200);
                border-radius: 6px;
                margin-bottom: 16px;
                overflow: hidden;
            }

            .section-header {
                padding: 18px 20px;
                border-bottom: 1px solid var(--ml-gray-100);
                display: flex;
                align-items: center;
                justify-content: space-between;
            }

            .section-title {
                font-size: 15px;
                font-weight: 600;
                color: var(--ml-gray-900);
            }

            .section-body { padding: 20px; }

            /* --- PRICE RANGE --- */
            .price-range {
                display: flex;
                align-items: center;
                gap: 16px;
            }

            .price-range-value {
                font-size: 14px;
                font-weight: 600;
                white-space: nowrap;
            }

            .price-range-value.low { color: var(--ml-blue-light); }
            .price-range-value.high { color: var(--ml-blue); }

            .price-range-bar {
                flex: 1;
                height: 6px;
                border-radius: 3px;
                background: linear-gradient(90deg, var(--ml-blue-light) 0%, var(--ml-yellow) 50%, var(--ml-green) 100%);
            }

            .saturation-tag {
                display: inline-block;
                margin-top: 12px;
                padding: 4px 10px;
                border-radius: 3px;
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.3px;
                background: var(--ml-blue-pale);
                color: var(--ml-blue-light);
            }

            /* --- TABLE --- */
            .data-table {
                width: 100%;
                border-collapse: collapse;
                font-size: 14px;
            }

            .data-table thead th {
                text-align: left;
                padding: 10px 16px;
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                color: var(--ml-gray-400);
                border-bottom: 1px solid var(--ml-gray-100);
            }

            .data-table tbody td {
                padding: 12px 16px;
                border-bottom: 1px solid var(--ml-gray-100);
                color: var(--ml-gray-800);
            }

            .data-table tbody tr:last-child td { border-bottom: none; }
            .data-table tbody tr:hover { background: var(--ml-gray-50); }

            .rank-badge {
                width: 24px;
                height: 24px;
                border-radius: 50%;
                background: var(--ml-yellow);
                display: inline-flex;
                align-items: center;
                justify-content: center;
                font-size: 12px;
                font-weight: 700;
                color: var(--ml-gray-900);
            }

            .seller-name { font-weight: 500; }
            .price-cell { font-weight: 600; color: var(--ml-gray-900); }
            .sales-cell { font-weight: 600; color: var(--ml-green); }

            /* --- INSIGHTS --- */
            .insights-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 12px;
            }

            @media (max-width: 768px) { .insights-grid { grid-template-columns: 1fr; } }

            .insight-card {
                padding: 16px 18px;
                border-radius: 4px;
                border-left: 3px solid;
            }

            .insight-card.price { background: var(--ml-green-pale); border-color: var(--ml-green); }
            .insight-card.opportunity { background: var(--ml-blue-pale); border-color: var(--ml-blue-light); }
            .insight-card.differentiator { background: #FFF8E1; border-color: #F5A623; }
            .insight-card.risk { background: var(--ml-red-pale); border-color: var(--ml-red); }
            .insight-card.recommendation { background: var(--ml-gray-50); border-color: var(--ml-gray-400); }
            .insight-card.estimate { background: var(--ml-blue-pale); border-color: var(--ml-blue); }

            .insight-card.price { grid-column: 1 / -1; }
            .insight-card.recommendation { grid-column: 1 / -1; }

            .insight-label {
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 6px;
            }

            .insight-card.price .insight-label { color: var(--ml-green); }
            .insight-card.opportunity .insight-label { color: var(--ml-blue-light); }
            .insight-card.differentiator .insight-label { color: #F5A623; }
            .insight-card.risk .insight-label { color: var(--ml-red); }
            .insight-card.recommendation .insight-label { color: var(--ml-gray-600); }
            .insight-card.estimate .insight-label { color: var(--ml-blue); }

            .insight-text {
                font-size: 14px;
                line-height: 1.5;
                color: var(--ml-gray-800);
            }

            .insight-list {
                list-style: none;
                padding: 0;
            }

            .insight-list li {
                font-size: 13px;
                line-height: 1.5;
                color: var(--ml-gray-800);
                padding: 3px 0 3px 16px;
                position: relative;
            }

            .insight-list li::before {
                content: '';
                position: absolute;
                left: 0;
                top: 11px;
                width: 6px;
                height: 6px;
                border-radius: 50%;
                background: currentColor;
                opacity: 0.4;
            }

            .insight-card.recommendation .insight-list {
                counter-reset: rec;
            }

            .insight-card.recommendation .insight-list li {
                padding-left: 24px;
                counter-increment: rec;
            }

            .insight-card.recommendation .insight-list li::before {
                content: counter(rec);
                width: 18px;
                height: 18px;
                border-radius: 50%;
                background: var(--ml-yellow);
                color: var(--ml-gray-900);
                font-size: 11px;
                font-weight: 700;
                display: flex;
                align-items: center;
                justify-content: center;
                opacity: 1;
                top: 5px;
            }

            /* --- EXPORT --- */
            .export-bar {
                display: flex;
                gap: 10px;
                justify-content: flex-end;
                padding: 20px 0;
            }

            .btn-export {
                padding: 10px 20px;
                border: 1px solid var(--ml-gray-200);
                border-radius: 4px;
                background: #fff;
                font-family: inherit;
                font-size: 13px;
                font-weight: 500;
                color: var(--ml-gray-800);
                cursor: pointer;
                display: flex;
                align-items: center;
                gap: 6px;
                transition: all 0.15s;
            }

            .btn-export:hover {
                border-color: var(--ml-blue-light);
                color: var(--ml-blue-light);
            }

            .btn-export svg { width: 16px; height: 16px; }

            /* --- CHART --- */
            .chart-container { position: relative; height: 220px; }

            /* --- ANIMATIONS --- */
            .fade-in {
                animation: fadeIn 0.3s ease-out;
            }

            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(8px); }
                to { opacity: 1; transform: translateY(0); }
            }

            .hidden { display: none !important; }
        </style>
    </head>
    <body>
        <!-- HEADER -->
        <header class="header">
            <div class="header-inner">
                <a class="logo" href="/">
                    <div class="logo-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="#FFE600" stroke-width="2.5" stroke-linecap="round">
                            <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
                        </svg>
                    </div>
                    <div class="logo-text">Market Research <span>Tool</span></div>
                </a>

                <div class="search-bar">
                    <input
                        type="text"
                        id="searchInput"
                        placeholder="Pesquisar produto no Mercado Livre..."
                        onkeypress="if(event.key==='Enter') searchProduct()"
                        autocomplete="off"
                    >
                    <button onclick="searchProduct()" id="searchBtn" aria-label="Pesquisar">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                            <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
                        </svg>
                    </button>
                </div>

                <div class="status-dot" title="Online"></div>
                <span id="demoBadge" class="hidden" style="font-size:11px;font-weight:600;background:#2D3277;color:#FFE600;padding:4px 10px;border-radius:3px;white-space:nowrap">DEMO</span>
            </div>
        </header>

        <main class="main">
            <!-- HERO / EMPTY STATE -->
            <div id="hero" class="hero">
                <h2>Analise o mercado antes de vender</h2>
                <p>Pesquise qualquer produto e descubra precos, concorrencia e o melhor preco para maximizar suas vendas.</p>
                <div class="hero-tags">
                    <span class="hero-tag" onclick="quickSearch(this)">iPhone 15 Pro</span>
                    <span class="hero-tag" onclick="quickSearch(this)">AirPods Pro</span>
                    <span class="hero-tag" onclick="quickSearch(this)">Samsung Galaxy S24</span>
                    <span class="hero-tag" onclick="quickSearch(this)">Cadeira Gamer</span>
                    <span class="hero-tag" onclick="quickSearch(this)">Teclado Mecanico</span>
                </div>
            </div>

            <!-- LOADING -->
            <div id="loading" class="loading hidden">
                <div class="spinner"></div>
                <p>Analisando mercado...</p>
                <p style="margin-top:6px">Coletando dados de 50+ anuncios</p>
            </div>

            <!-- ERROR -->
            <div id="error" class="error-box hidden">
                <strong>Erro na pesquisa</strong>
                <p id="errorMsg"></p>
            </div>

            <!-- RESULTS -->
            <div id="results" class="hidden fade-in">
                <!-- QUERY TITLE -->
                <div style="margin-bottom:20px">
                    <p style="font-size:13px;color:var(--ml-gray-400)">Resultados para</p>
                    <h2 id="queryTitle" style="font-size:22px;font-weight:700;letter-spacing:-0.3px;color:var(--ml-gray-900)">-</h2>
                </div>

                <!-- STAT CARDS -->
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-label">Preco Medio</div>
                        <div class="stat-value" id="avgPrice">-</div>
                    </div>
                    <div class="stat-card highlight">
                        <div class="stat-label">Preco Recomendado</div>
                        <div class="stat-value" id="recommendedPrice">-</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Anuncios</div>
                        <div class="stat-value" id="totalItems">-</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Demanda</div>
                        <div class="stat-value" id="demandLevel" style="font-size:18px">-</div>
                    </div>
                </div>

                <!-- PRICE RANGE -->
                <div class="section">
                    <div class="section-body">
                        <div class="price-range">
                            <span class="price-range-value low" id="minPrice">-</span>
                            <div class="price-range-bar"></div>
                            <span class="price-range-value high" id="maxPrice">-</span>
                        </div>
                        <span class="saturation-tag" id="saturationLevel">-</span>
                    </div>
                </div>

                <!-- CHART -->
                <div class="section">
                    <div class="section-header">
                        <span class="section-title">Distribuicao de Precos</span>
                    </div>
                    <div class="section-body">
                        <div class="chart-container">
                            <canvas id="priceChart"></canvas>
                        </div>
                    </div>
                </div>

                <!-- TOP SELLERS -->
                <div class="section">
                    <div class="section-header">
                        <span class="section-title">Top Concorrentes</span>
                    </div>
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th style="width:48px">#</th>
                                <th>Vendedor</th>
                                <th>Preco Medio</th>
                                <th>Anuncios</th>
                                <th>Vendas</th>
                            </tr>
                        </thead>
                        <tbody id="topSellersTable"></tbody>
                    </table>
                </div>

                <!-- INSIGHTS -->
                <div class="section">
                    <div class="section-header">
                        <span class="section-title">Insights</span>
                    </div>
                    <div class="section-body">
                        <div id="insightsContainer" class="insights-grid"></div>
                    </div>
                </div>

                <!-- EXPORT -->
                <div class="export-bar">
                    <button class="btn-export" onclick="exportJSON()">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>
                        JSON
                    </button>
                    <button class="btn-export" onclick="exportCSV()">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>
                        CSV
                    </button>
                </div>
            </div>
        </main>

        <script>
            let currentData = null;
            let chartInstance = null;

            function quickSearch(el) {
                document.getElementById('searchInput').value = el.textContent;
                searchProduct();
            }

            async function searchProduct() {
                const query = document.getElementById('searchInput').value.trim();
                if (!query) return;

                document.getElementById('hero').classList.add('hidden');
                document.getElementById('loading').classList.remove('hidden');
                document.getElementById('results').classList.add('hidden');
                document.getElementById('error').classList.add('hidden');
                document.getElementById('searchBtn').disabled = true;

                try {
                    const response = await fetch('/api/research?query=' + encodeURIComponent(query));
                    const data = await response.json();

                    if (data.error) {
                        document.getElementById('errorMsg').textContent = data.error;
                        document.getElementById('error').classList.remove('hidden');
                    } else {
                        currentData = data;
                        displayResults(data);
                        document.getElementById('results').classList.remove('hidden');
                    }
                } catch (err) {
                    document.getElementById('errorMsg').textContent = err.message;
                    document.getElementById('error').classList.remove('hidden');
                } finally {
                    document.getElementById('loading').classList.add('hidden');
                    document.getElementById('searchBtn').disabled = false;
                }
            }

            function fmt(v) { return v != null ? 'R$ ' + Number(v).toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '-'; }

            function displayResults(data) {
                const stats = data.statistics || {};
                const insights = data.insights || {};

                document.getElementById('queryTitle').textContent = data.query || '-';
                if (data.demo_mode) document.getElementById('demoBadge').classList.remove('hidden');
                document.getElementById('avgPrice').textContent = fmt(stats.avg_price);
                document.getElementById('recommendedPrice').textContent = fmt(insights.recommended_price);
                document.getElementById('totalItems').textContent = data.total_items || '0';
                document.getElementById('demandLevel').textContent = data.demand_level || '-';
                document.getElementById('minPrice').textContent = fmt(stats.min_price);
                document.getElementById('maxPrice').textContent = fmt(stats.max_price);
                document.getElementById('saturationLevel').textContent = data.saturation_level || '-';

                drawChart(data);
                displayTopSellers(data.top_sellers || []);
                displayInsights(insights);
            }

            function drawChart(data) {
                const stats = data.statistics || {};
                const ctx = document.getElementById('priceChart').getContext('2d');

                if (chartInstance) chartInstance.destroy();

                chartInstance = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: ['Minimo', 'Mediana', 'Medio', 'Maximo', 'Sugerido'],
                        datasets: [{
                            label: 'Preco (R$)',
                            data: [
                                stats.min_price,
                                stats.median_price,
                                stats.avg_price,
                                stats.max_price,
                                data.insights?.recommended_price
                            ],
                            backgroundColor: ['#3483FA', '#2D3277', '#3483FA', '#2D3277', '#00A650'],
                            borderRadius: 3,
                            barPercentage: 0.6,
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false },
                            tooltip: {
                                backgroundColor: '#1A1A1A',
                                titleFont: { family: 'DM Sans', size: 12 },
                                bodyFont: { family: 'DM Sans', size: 13 },
                                padding: 10,
                                cornerRadius: 4,
                                callbacks: { label: ctx => fmt(ctx.raw) }
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: false,
                                grid: { color: '#F0F0F0', drawBorder: false },
                                ticks: {
                                    font: { family: 'DM Sans', size: 12 },
                                    color: '#999',
                                    callback: v => 'R$ ' + v.toLocaleString('pt-BR')
                                }
                            },
                            x: {
                                grid: { display: false },
                                ticks: { font: { family: 'DM Sans', size: 12 }, color: '#999' }
                            }
                        }
                    }
                });
            }

            function displayTopSellers(sellers) {
                const html = sellers.slice(0, 5).map((s, i) =>
                    '<tr>' +
                    '<td><span class="rank-badge">' + (i + 1) + '</span></td>' +
                    '<td class="seller-name">' + (s.nickname || 'Vendedor #' + s.seller_id) + '</td>' +
                    '<td class="price-cell">' + fmt(s.avg_price) + '</td>' +
                    '<td>' + s.count + '</td>' +
                    '<td class="sales-cell">' + s.sold_quantity + '</td>' +
                    '</tr>'
                ).join('');
                document.getElementById('topSellersTable').innerHTML = html;
            }

            function displayInsights(insights) {
                let html = '';

                if (insights.recommended_price) {
                    html += '<div class="insight-card price">' +
                        '<div class="insight-label">Preco Recomendado: ' + fmt(insights.recommended_price) + '</div>' +
                        '<p class="insight-text">' + (insights.price_reasoning || '') + '</p></div>';
                }

                if (insights.opportunities?.length) {
                    html += '<div class="insight-card opportunity">' +
                        '<div class="insight-label">Oportunidades</div>' +
                        '<ul class="insight-list">' + insights.opportunities.map(i => '<li>' + i + '</li>').join('') + '</ul></div>';
                }

                if (insights.differentiators?.length) {
                    html += '<div class="insight-card differentiator">' +
                        '<div class="insight-label">Diferenciais</div>' +
                        '<ul class="insight-list">' + insights.differentiators.map(i => '<li>' + i + '</li>').join('') + '</ul></div>';
                }

                if (insights.risks?.length) {
                    html += '<div class="insight-card risk">' +
                        '<div class="insight-label">Riscos</div>' +
                        '<ul class="insight-list">' + insights.risks.map(i => '<li>' + i + '</li>').join('') + '</ul></div>';
                }

                if (insights.recommendations?.length) {
                    html += '<div class="insight-card recommendation">' +
                        '<div class="insight-label">Recomendacoes</div>' +
                        '<ul class="insight-list">' + insights.recommendations.map(i => '<li>' + i + '</li>').join('') + '</ul></div>';
                }

                if (insights.estimated_sales_per_week) {
                    html += '<div class="insight-card estimate">' +
                        '<div class="insight-label">Estimativa</div>' +
                        '<p class="insight-text">' + insights.estimated_sales_per_week + ' vendas estimadas por semana' +
                        (insights.estimated_revenue ? ' &mdash; ' + insights.estimated_revenue : '') + '</p></div>';
                }

                document.getElementById('insightsContainer').innerHTML = html;
            }

            function exportJSON() {
                if (!currentData) return;
                const blob = new Blob([JSON.stringify(currentData, null, 2)], {type: 'application/json'});
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url; a.download = 'market-research.json'; a.click();
                URL.revokeObjectURL(url);
            }

            function exportCSV() {
                if (!currentData) return;
                let csv = 'Produto,Preco,Vendedor,Vendas\\n';
                (currentData.items || []).forEach(item => {
                    csv += '"' + item.title.replace(/"/g, '""') + '",' + item.price + ',"' + (item.seller_nickname || '') + '",' + item.sold_quantity + '\\n';
                });
                const blob = new Blob([csv], {type: 'text/csv'});
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url; a.download = 'market-research.csv'; a.click();
                URL.revokeObjectURL(url);
            }
        </script>
    </body>
    </html>
    """

@app.get("/api/research")
async def research(query: str):
    """Pesquisa de mercado completa"""
    try:
        logger.info(f"PESQUISA: {query}")

        market_data = researcher.analyze_search_results(query)

        if "error" in market_data:
            return market_data

        insights = analyzer.generate_insights(market_data)
        market_data["insights"] = insights

        logger.info(f"PESQUISA CONCLUIDA: {query}")

        return market_data

    except Exception as e:
        logger.error(f"Erro: {e}")
        return {"error": str(e)}

@app.get("/api/status")
async def status():
    return {"status": "online", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    logger.info("Iniciando servidor em http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
