let currentData = null;
let platformChart = null;
let trendChart = null;

const PLATFORM_COLORS = {
    '京东': '#e74c3c',
    '淘宝': '#f39c12',
    '拼多多': '#e67e22'
};

document.addEventListener('DOMContentLoaded', () => {
    loadDemoData();
});

function getSelectedPlatforms() {
    const checkboxes = document.querySelectorAll('.platform-tag input[type="checkbox"]:checked');
    return Array.from(checkboxes).map(cb => cb.value);
}

async function loadDemoData() {
    try {
        showLoading(true);
        const response = await fetch('/api/demo');
        const result = await response.json();
        if (result.success) {
            currentData = result.data;
            renderResults(result.data);
        }
    } catch (e) {
        console.error('加载演示数据失败:', e);
    } finally {
        showLoading(false);
    }
}

async function doSearch() {
    const keyword = document.getElementById('keywordInput').value.trim();
    if (!keyword) {
        alert('请输入搜索关键词');
        return;
    }

    const platforms = getSelectedPlatforms();
    if (platforms.length === 0) {
        alert('请至少选择一个平台');
        return;
    }

    const pageSize = parseInt(document.getElementById('pageSize').value);

    showLoading(true);
    document.getElementById('results').style.display = 'none';

    try {
        const btn = document.getElementById('searchBtn');
        btn.disabled = true;
        btn.querySelector('.btn-text').style.display = 'none';
        btn.querySelector('.btn-loading').style.display = 'inline';

        const response = await fetch('/api/search', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                keyword,
                platforms,
                page_size: pageSize,
                use_mock: true
            })
        });

        const result = await response.json();

        if (result.success) {
            currentData = result.data;
            renderResults(result.data);
        } else {
            alert('搜索失败: ' + (result.error || '未知错误');
        }
    } catch (e) {
        alert('搜索出错: ' + e.message);
    } finally {
        showLoading(false);
        const btn = document.getElementById('searchBtn');
        btn.disabled = false;
        btn.querySelector('.btn-text').style.display = 'inline';
        btn.querySelector('.btn-loading').style.display = 'none';
    }
}

function showLoading(show) {
    document.getElementById('loading').style.display = show ? 'block' : 'none';
}

function renderResults(data) {
    document.getElementById('results').style.display = 'block';

    if (data.cheapest) {
        document.getElementById('statCheapest').textContent = '¥' + data.cheapest.price.toFixed(2);
        document.getElementById('statCheapestPlatform').textContent = data.cheapest.platform + ' | ' + data.cheapest.shop_name;
    }

    if (data.best_value) {
        document.getElementById('statBestValue').textContent = '¥' + data.best_value.price.toFixed(2);
        document.getElementById('statBestValuePlatform').textContent = data.best_value.platform + ' | 销量' + formatNumber(data.best_value.sales);
    }

    document.getElementById('statAvg').textContent = '¥' + data.avg_price.toFixed(2);
    document.getElementById('statTotal').textContent = '共 ' + data.total + ' 件商品';

    if (data.highest_rated) {
        document.getElementById('statRated').textContent = data.highest_rated.shop_rating.toFixed(2) + ' 分';
        document.getElementById('statRatedPlatform').textContent = data.highest_rated.platform + ' | ' + data.highest_rated.shop_name;
    }

    renderPlatformChart(data);
    renderTrendChart(data);
    renderProductList(data.products);
}

function renderPlatformChart(data) {
    const ctx = document.getElementById('platformChart').getContext('2d');

    if (platformChart) {
        platformChart.destroy();
    }

    const stats = data.platform_stats;
    const platforms = Object.keys(stats);
    const avgPrices = platforms.map(p => stats[p].avg_price);
    const minPrices = platforms.map(p => stats[p].min_price);
    const maxPrices = platforms.map(p => stats[p].max_price);
    const colors = platforms.map(p => PLATFORM_COLORS[p] || '#3498db');

    platformChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: platforms,
            datasets: [
                {
                    label: '最低价',
                    data: minPrices,
                    backgroundColor: 'rgba(39, 174, 96, 0.7)',
                    borderColor: '#27ae60',
                    borderWidth: 1
                },
                {
                    label: '平均价',
                    data: avgPrices,
                    backgroundColor: 'rgba(52, 152, 219, 0.7)',
                    borderColor: '#3498db',
                    borderWidth: 1
                },
                {
                    label: '最高价',
                    data: maxPrices,
                    backgroundColor: 'rgba(231, 76, 60, 0.7)',
                    borderColor: '#e74c3c',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                }
            },
                scales: {
                    y: {
                        beginAtZero: false,
                        ticks: {
                            callback: function(value) {
                                return '¥' + value;
                            }
                        }
                    }
                }
        }
    });
}

function renderTrendChart(data) {
    const ctx = document.getElementById('trendChart').getContext('2d');

    if (trendChart) {
        trendChart.destroy();
    }

    const product = data.best_value || data.cheapest || (data.products && data.products[0]);
    if (!product) return;

    const trendData = generateMockTrend(product.price, 30);

    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: trendData.map(d => d.date),
            datasets: [{
                label: '价格 (¥)',
                data: trendData.map(d => d.price),
                borderColor: '#e74c3c',
                backgroundColor: 'rgba(231, 76, 60, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 2,
                pointHoverRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return '¥' + context.parsed.y.toFixed(2);
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        maxTicksLimit: 8,
                        maxRotation: 45
                    }
                },
                y: {
                    ticks: {
                        callback: function(value) {
                            return '¥' + value;
                        }
                    }
                }
            }
        }
    });
}

function generateMockTrend(currentPrice, days) {
    const trend = [];
    const now = new Date();
    let basePrice = currentPrice * (1 + (Math.random() - 0.5) * 0.3);

    for (let i = days; i >= 0; i--) {
        const date = new Date(now);
        date.setDate(date.getDate() - i);
        const noise = (Math.random() - 0.5) * 0.1;
        const trendFactor = 1 + (i / days) * (Math.random() - 0.5) * 0.2;
        let price = basePrice * trendFactor * (1 + noise);
        price = Math.max(price, currentPrice * 0.7);
        price = Math.round(price * 100) / 100;

        trend.push({
            date: date.toISOString().split('T')[0],
            price: price
        });
    }

    trend[trend.length - 1].price = currentPrice;
    return trend;
}

function renderProductList(products) {
    const list = document.getElementById('productList');
    list.innerHTML = '';

    products.forEach((product, index) => {
        const item = document.createElement('div');
        item.className = 'product-item';

        let isCheapest = currentData && currentData.cheapest &&
            product.product_id === currentData.cheapest.product_id;
        let isBestValue = currentData && currentData.best_value &&
            product.product_id === currentData.best_value.product_id;

        if (isBestValue) item.classList.add('best-value');
        else if (isCheapest) item.classList.add('cheapest');

        let rankClass = 'product-rank';
        if (index === 0) rankClass += ' top1';
        else if (index === 1) rankClass += ' top2';
        else if (index === 2) rankClass += ' top3';

        const platformClass = 'platform-badge platform-' + getPlatformKey(product.platform);

        let badges = '';
        if (isBestValue) {
            badges += '<span class="badge-recommend">⭐ 性价比之选</span>';
        }
        if (isCheapest && !isBestValue) {
            badges += '<span class="badge-cheapest">💰 最低价</span>';
        }

        const discountHtml = product.discount > 0
            ? `<div class="product-discount">省${product.discount.toFixed(1)}%</div>`
            : '';

        const originalPriceHtml = product.original_price
            ? `<div class="product-original-price">¥${product.original_price.toFixed(2)}</div>`
            : '';

        item.innerHTML = `
            <div class="${rankClass}">${index + 1}</div>
            <div class="product-info">
                <div class="product-name">
                    ${product.name}
                    ${badges}
                </div>
                <div class="product-meta">
                    <span class="${platformClass}">${product.platform}</span>
                    <span class="shop-name">🏪 ${product.shop_name}</span>
                </div>
                <div class="product-stats">
                    <span class="sales-count">📦 销量 ${formatNumber(product.sales)}</span>
                    <span class="rating-score">⭐ ${product.shop_rating.toFixed(2)}分</span>
                </div>
            </div>
            <div class="product-price-info">
                <div class="product-price">¥${product.price.toFixed(2)}</div>
                ${originalPriceHtml}
                ${discountHtml}
            </div>
        `;

        list.appendChild(item);
    });
}

function getPlatformKey(platform) {
    const map = {
        '京东': 'jd',
        '淘宝': 'taobao',
        '拼多多': 'pdd'
    };
    return map[platform] || 'jd';
}

function formatNumber(num) {
    if (num >= 10000) {
        return (num / 10000).toFixed(1) + '万';
    }
    return num.toLocaleString();
}

function sortProducts() {
    if (!currentData) return;

    const sortBy = document.getElementById('sortSelect').value;
    let products = [...currentData.products];

    switch (sortBy) {
        case 'price':
            products.sort((a, b) => a.price - b.price);
            break;
        case 'price-desc':
            products.sort((a, b) => b.price - a.price);
            break;
        case 'sales':
            products.sort((a, b) => b.sales - a.sales);
            break;
        case 'rating':
            products.sort((a, b) => b.shop_rating - a.shop_rating);
            break;
        case 'value':
            products.sort((a, b) => (b.value_score || 0) - (a.value_score || 0);
            break;
    }

    renderProductList(products);
}

document.getElementById('keywordInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        doSearch();
    }
});
