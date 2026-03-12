document.addEventListener('DOMContentLoaded', () => {
    // --- State Management ---
    let token = localStorage.getItem('token');
    let chart = null;

    // --- DOM Elements ---
    const authSection = document.getElementById('auth-section');
    const dashboardSection = document.getElementById('dashboard-section');
    const loginForm = document.getElementById('login-form');
    const registerForm = document.getElementById('register-form');
    const weightForm = document.getElementById('weight-form');
    const dietForm = document.getElementById('diet-form');
    const tabLogin = document.getElementById('tab-login');
    const tabRegister = document.getElementById('tab-register');
    const logoutBtn = document.getElementById('logout-btn');
    const recordList = document.getElementById('record-list');
    const toast = document.getElementById('toast');
    const addWaterBtn = document.getElementById('add-water-btn');
    const listTitle = document.getElementById('list-title');

    // --- Tab Switching ---
    document.querySelectorAll('.action-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            const target = tab.dataset.target;
            document.querySelectorAll('.action-tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.action-box').forEach(b => b.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(target).classList.add('active');

            // 更新紀錄列表標題
            if (target === 'weight-form-box') {
                listTitle.innerText = '最近體重紀錄';
                loadAndRenderRecords('weight');
            } else {
                listTitle.innerText = '今日飲食紀錄';
                loadAndRenderRecords('diet');
            }
        });
    });

    // --- Tab Switching ---
    tabLogin.addEventListener('click', () => {
        tabLogin.classList.add('active');
        tabRegister.classList.remove('active');
        loginForm.classList.add('active');
        registerForm.classList.remove('active');
    });

    tabRegister.addEventListener('click', () => {
        tabRegister.classList.add('active');
        tabLogin.classList.remove('active');
        registerForm.classList.add('active');
        loginForm.classList.remove('active');
    });

    // --- Toast Notification ---
    function showToast(message, isError = false) {
        toast.innerText = message;
        toast.style.background = isError ? '#ef4444' : '#6366f1';
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 3000);
    }

    // --- API Handlers ---
    async function apiRequest(endpoint, method = 'GET', body = null, isAuth = true) {
        const headers = { 'Content-Type': 'application/json' };
        if (isAuth && token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        const config = { method, headers };
        if (body) config.body = JSON.stringify(body);

        try {
            const response = await fetch(endpoint, config);
            const data = await response.json();

            if (!response.ok) {
                if (response.status === 401) logout();
                throw new Error(data.detail || '發生錯誤');
            }
            return data;
        } catch (error) {
            showToast(error.message, true);
            throw error;
        }
    }

    // --- Auth Logic ---
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('login-username').value;
        const password = document.getElementById('login-password').value;

        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);

        try {
            const response = await fetch('/auth/login', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();

            if (!response.ok) throw new Error(data.detail || '登入失敗');

            token = data.access_token;
            localStorage.setItem('token', token);
            initApp();
        } catch (error) {
            showToast(error.message, true);
        }
    });

    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const userData = {
            username: document.getElementById('reg-username').value,
            email: document.getElementById('reg-email').value,
            password: document.getElementById('reg-password').value,
            gender: document.getElementById('reg-gender').value,
            height_cm: parseFloat(document.getElementById('reg-height').value),
            target_weight: parseFloat(document.getElementById('reg-target').value),
            activity_level: document.getElementById('reg-activity').value,
            goal: document.getElementById('reg-goal').value
        };

        try {
            await apiRequest('/auth/register', 'POST', userData, false);
            showToast('註冊成功！請登入');
            tabLogin.click();
        } catch (error) { /* Error handled in apiRequest */ }
    });

    function logout() {
        token = null;
        localStorage.removeItem('token');
        authSection.classList.add('active');
        dashboardSection.classList.remove('active');
    }

    logoutBtn.addEventListener('click', logout);

    // --- Dashboard Data Loading ---
    async function initApp() {
        if (!token) return;

        authSection.classList.remove('active');
        dashboardSection.classList.add('active');

        try {
            const activeTab = document.querySelector('.action-tab.active').dataset.target;

            // 同步獲取基礎數據
            const [dashboardData, weightRecords, dietSummary, waterSummary] = await Promise.all([
                apiRequest('/records/dashboard'),
                apiRequest('/records/'),
                apiRequest('/diet/summary'),
                apiRequest('/water/summary')
            ]);

            renderDashboard(dashboardData);
            renderDietSummary(dietSummary, dashboardData.latest_metrics?.suggested_daily_calories);
            renderWaterSummary(waterSummary);
            renderChart(weightRecords);

            // 根據當前頁籤決定渲染哪個列表，避免重複渲染且保持性能
            if (activeTab === 'weight-form-box') {
                renderWeightRecords(weightRecords);
            } else {
                const dietRecords = await apiRequest('/diet/');
                renderDietRecords(dietRecords);
            }
        } catch (error) {
            console.error(error);
        }
    }

    async function loadAndRenderRecords(type) {
        try {
            if (type === 'weight') {
                const records = await apiRequest('/records/');
                renderWeightRecords(records);
            } else {
                const records = await apiRequest('/diet/');
                renderDietRecords(records);
            }
        } catch (e) { }
    }

    function renderDietSummary(data, targetCal) {
        const consumed = data.summary.calories || 0;
        document.getElementById('consumed-cal').innerText = consumed;

        if (targetCal) {
            const remaining = Math.max(0, targetCal - consumed);
            document.getElementById('remaining-cal').innerText = Math.round(remaining);
            const percent = Math.min(100, (consumed / targetCal) * 100);
            document.getElementById('cal-progress').style.width = percent + '%';
        }
    }

    function renderWaterSummary(data) {
        const amount = data.total_amount_ml || 0;
        document.getElementById('water-amount').innerText = amount;

        // 假設目標 2000ml
        const percent = Math.min(100, (amount / 2000) * 100);
        document.getElementById('water-level').style.height = percent + '%';
    }

    function renderWeightRecords(records) {
        const scrollTop = recordList.scrollTop; // 紀錄當前捲動位置
        recordList.innerHTML = '';
        records.slice(0, 15).forEach(rec => {
            const li = document.createElement('li');
            li.className = 'record-item';
            li.innerHTML = `
                <span class="record-date">${rec.record_date}</span>
                <span class="record-weight">${rec.weight_kg} kg</span>
            `;
            recordList.appendChild(li);
        });
        recordList.scrollTop = scrollTop; // 恢復捲動位置
    }

    function renderDietRecords(records) {
        const scrollTop = recordList.scrollTop;
        recordList.innerHTML = '';
        records.slice(0, 15).forEach(rec => {
            const li = document.createElement('li');
            li.className = 'record-item';
            li.innerHTML = `
                <span class="record-date">${rec.food_name}</span>
                <span class="record-weight">${rec.calories} kcal</span>
            `;
            recordList.appendChild(li);
        });
        recordList.scrollTop = scrollTop;
    }

    function renderDashboard(data) {
        document.getElementById('display-username').innerText = data.user_info.username;

        if (data.latest_metrics) {
            document.getElementById('bmr-value').innerText = data.latest_metrics.bmr;
            document.getElementById('tdee-value').innerText = data.latest_metrics.tdee;
            document.getElementById('target-cal-value').innerText = data.latest_metrics.suggested_daily_calories;
        } else {
            showToast('請先新增一次體重紀錄來計算健康指標');
        }
    }

    function renderRecords(records) {
        recordList.innerHTML = '';
        records.slice(0, 10).forEach(rec => {
            const li = document.createElement('li');
            li.className = 'record-item';
            li.innerHTML = `
                <span class="record-date">${rec.record_date}</span>
                <span class="record-weight">${rec.weight_kg} kg</span>
            `;
            recordList.appendChild(li);
        });
    }

    function renderChart(records) {
        const ctx = document.getElementById('weightChart').getContext('2d');
        const sortedRecords = [...records].sort((a, b) => new Date(a.record_date) - new Date(b.record_date));

        const labels = sortedRecords.map(r => r.record_date);
        const data = sortedRecords.map(r => r.weight_kg);

        if (chart) chart.destroy();

        // 處理單點數據的縮放問題
        const minWeight = data.length > 0 ? Math.min(...data) - 5 : 0;
        const maxWeight = data.length > 0 ? Math.max(...data) + 5 : 100;

        chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: '體重 (kg)',
                    data: data,
                    borderColor: '#6366f1',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 3,
                    pointBackgroundColor: '#fff',
                    pointBorderColor: '#6366f1',
                    pointRadius: 6,
                    pointHoverRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index',
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        titleFont: { size: 14 },
                        bodyFont: { size: 14 },
                        padding: 12,
                        cornerRadius: 10,
                        displayColors: false
                    }
                },
                scales: {
                    y: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: {
                            color: '#94a3b8',
                            font: { size: 12 }
                        },
                        suggestedMin: minWeight,
                        suggestedMax: maxWeight
                    },
                    x: {
                        grid: { display: false },
                        ticks: {
                            color: '#94a3b8',
                            font: { size: 12 },
                            maxRotation: 45,
                            minRotation: 45
                        }
                    }
                }
            }
        });
    }

    // --- Record Submission ---
    weightForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const weight = parseFloat(document.getElementById('weight-input').value);
        const fat = parseFloat(document.getElementById('fat-input').value) || null;

        try {
            await apiRequest('/records/', 'POST', {
                weight_kg: weight,
                body_fat_percentage: fat
            });
            showToast('體重紀錄已更新');
            weightForm.reset();
            initApp();
        } catch (error) { /* Handle in apiRequest */ }
    });

    dietForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const foodName = document.getElementById('food-name').value;
        const calories = parseFloat(document.getElementById('food-cal').value);
        const mealType = document.getElementById('meal-type').value;

        try {
            await apiRequest('/diet/', 'POST', {
                food_name: foodName,
                calories: calories,
                meal_type: mealType
            });
            showToast('飲食紀錄已更新');
            dietForm.reset();
            initApp();
        } catch (error) { /* Handle in apiRequest */ }
    });

    addWaterBtn.addEventListener('click', async () => {
        try {
            await apiRequest('/water/', 'POST', {
                amount_ml: 250
            });
            showToast('好水 +250ml !');
            initApp();
        } catch (error) { /* Handle in apiRequest */ }
    });

    // Auto-login
    if (token) initApp();
});
