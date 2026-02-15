class ArenaCanvas {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.dotGrid = document.getElementById('dot-grid');

        // حالة الواجهة (Camera State)
        this.scale = 1;
        this.offsetX = 0;
        this.offsetY = 0;

        // ثوابت الحركة
        this.minScale = 0.2;
        this.maxScale = 5.0;

        // بيانات الوكلاء (Nodes)
        this.nodes = [
            { id: 'market', title: 'رصد السوق', x: -350, y: 0, color: '#00d2ff', value: '$...' },
            { id: 'brain', title: 'العقل السيادي', x: 0, y: 0, color: '#ffcf33', value: 'ننتظر النبض...' },
            { id: 'court', title: 'المحكمة العليا', x: 350, y: 0, color: '#ff3131', value: 'الجلسة مغلقة' },
            { id: 'executor', title: 'منفذ الصفقات', x: 0, y: 250, color: '#39ff14', value: 'متأهب' }
        ];

        this.init();
    }

    init() {
        this.resize();
        window.addEventListener('resize', () => this.resize());
        this.setupInteractions();
        this.connectWS();
        this.updateSessionStatus(); // تحديث أولي
        this.render();
    }

    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
    }

    setupInteractions() {
        let isDragging = false;
        let lastX, lastY;

        // السحب والتحريك (Pan)
        this.canvas.addEventListener('mousedown', (e) => {
            isDragging = true;
            this.canvas.style.cursor = 'grabbing';
            lastX = e.clientX;
            lastY = e.clientY;
        });

        window.addEventListener('mousemove', (e) => {
            if (!isDragging) return;
            this.offsetX += (e.clientX - lastX);
            this.offsetY += (e.clientY - lastY);
            lastX = e.clientX;
            lastY = e.clientY;
            this.updateGrid();
        });

        window.addEventListener('mouseup', () => {
            isDragging = false;
            this.canvas.style.cursor = 'grab';
        });

        // الزووم عبر السكرول (Smooth Scroll Zoom)
        window.addEventListener('wheel', (e) => {
            e.preventDefault();
            const zoomSpeed = 0.001;
            const delta = -e.deltaY;
            const oldScale = this.scale;
            this.scale = Math.min(Math.max(this.scale + delta * zoomSpeed * this.scale, this.minScale), this.maxScale);

            this.updateGrid();
        }, { passive: false });

        // أزرار التحكم
        document.getElementById('btn-zoom-in').onclick = () => { this.scale *= 1.2; this.updateGrid(); };
        document.getElementById('btn-zoom-out').onclick = () => { this.scale /= 1.2; this.updateGrid(); };
        document.getElementById('btn-reset').onclick = async (e) => {
            // UI Reset (Scale/Offset)
            this.scale = 1;
            this.offsetX = 0;
            this.offsetY = 0;
            this.updateGrid();

            // 👑 SOVEREIGN ZERO-STATE COMMAND (Triggered by Alt+Click or Confirmation)
            if (e.altKey || confirm("⚡ هل تريد تفعيل بروتوكول التصفير الشامل وإعادة تشغيل المحاكاة؟\n(Zero-State Reset & Run Flashback)")) {
                try {
                    console.log("🧹 Initializing Sovereign Reset...");
                    const resetRes = await fetch('/api/sovereign/zero_state', { method: 'POST' });
                    const rData = await resetRes.json();

                    if (rData.status === "success") {
                        alert("✅ تم تصفير النظام بنجاح. يتم الآن إطلاق المحاكاة...");
                        await fetch('/api/sovereign/run_flashback', { method: 'POST' });
                    }
                } catch (err) {
                    console.error("❌ Control Bridge Error:", err);
                    alert("⚠️ فشل الاتصال بالجسر السيادي.");
                }
            }
        };
    }

    updateGrid() {
        // تحديث خلفية النقاط لتماشي الكاميرا
        if (this.dotGrid) {
            this.dotGrid.style.transform = `translate(${this.offsetX}px, ${this.offsetY}px) scale(${this.scale})`;
            this.dotGrid.style.opacity = Math.min(this.scale + 0.2, 0.8);
        }
    }

    connectWS() {
        const ws = new WebSocket(`ws://${window.location.host}/ws`);
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.handleEvent(data);
        };
        ws.onclose = () => {
            setTimeout(() => this.connectWS(), 3000);
        };
    }

    handleEvent(data) {
        if (data.topic === 'market.ohlcv') {
            const price = data.payload.close;
            document.querySelector('#live-price').innerText = `$${price.toLocaleString()}`;
            this.updateNode('market', `$${price.toLocaleString()}`);
        } else if (data.topic === 'court.mandate') {
            this.updateNode('court', `قرار: ${data.payload.verdict.action}`);
        } else if (data.topic === 'court.loyalty_update') {
            // تثبيت القضاة: دمج البيانات الجديدة مع البيانات القديمة لضمان عدم اختفاء أي قاضي
            const node = this.nodes.find(n => n.id === 'court');
            if (!node.fullStats) node.fullStats = {};

            // دمج الإحصائيات الجديدة
            Object.keys(data.payload).forEach(name => {
                node.fullStats[name] = data.payload[name];
            });

            this.updateNode('court', node.fullStats);
        } else if (data.topic === 'exchange.balance_update') {
            console.log('dd')
            console.log(data.payload.balance)
            console.log('dd')
            document.querySelector('#system-balance').innerText = `$${data.payload.balance.toFixed(2)}`;
            const posCount = document.querySelector('#position-count');
            if (posCount && data.payload.position_count !== undefined) {
                posCount.innerText = data.payload.position_count;
                posCount.style.display = data.payload.position_count > 0 ? 'inline-block' : 'none';
            }
        }
        this.addToLog(data);
    }

    updateNode(id, value) {
        const node = this.nodes.find(n => n.id === id);
        if (node) node.value = value;
    }

    updateSessionStatus() {
        const now = new Date();
        const utcHour = now.getUTCHours();
        const utcMinutes = now.getUTCMinutes();

        // جلسة لندن (08:00 - 16:00 UTC)
        // جلسة نيويورك (13:00 - 21:00 UTC)
        // النافذة المفتوحة الشاملة: 08:00 إلى 21:00 UTC
        const isOpen = (utcHour >= 8 && utcHour < 21);

        const sessionEl = document.getElementById('trading-session');
        if (sessionEl) {
            sessionEl.innerText = isOpen ? "Open Time 🟢" : "Close Time 🔴";
            sessionEl.style.color = isOpen ? "var(--accent-green)" : "var(--accent-red)";
        }

        // تحديث قيمة عقدة Chronos أيضاً
        this.updateNode('chronos', isOpen ? "ACTIVE SESSION" : "DORMANT");
    }

    addToLog(data) {
        const log = document.getElementById('log-list');
        const li = document.createElement('li');
        li.innerHTML = `<span style="color:var(--accent-neon)">${data.topic}:</span> ${data.sender}`;
        log.prepend(li);
        if (log.children.length > 20) log.lastChild.remove();
    }

    render() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.ctx.save();
        this.ctx.translate(this.canvas.width / 2 + this.offsetX, this.canvas.height / 2 + this.offsetY);
        this.ctx.scale(this.scale, this.scale);

        this.drawLinks();
        this.nodes.forEach(node => this.drawNode(node));

        // تحديث الوقت كل 30 ثانية
        if (Date.now() % 30000 < 100) this.updateSessionStatus();

        this.ctx.restore();
        requestAnimationFrame(() => this.render());
    }

    drawLinks() {
        const time = Date.now() / 1000;
        this.ctx.strokeStyle = 'rgba(0, 242, 255, 0.15)';
        this.ctx.setLineDash([10, 5]);
        this.ctx.lineDashOffset = -time * 20; // تأثير الحركة
        this.ctx.lineWidth = 1.5;

        this.ctx.beginPath();
        // من السوق إلى العقل
        this.ctx.moveTo(-350, 0); this.ctx.lineTo(0, 0);
        // من العقل إلى المحكمة
        this.ctx.moveTo(0, 0); this.ctx.lineTo(350, 0);
        // من العقل إلى المنفذ
        this.ctx.moveTo(0, 0); this.ctx.lineTo(0, 250);
        this.ctx.stroke();
        this.ctx.setLineDash([]); // إعادة الضبط
    }

    drawNode(node) {
        const isCourt = node.id === 'court';
        const w = isCourt ? 300 : 260, h = isCourt ? 180 : 90;
        const time = Date.now() / 1000;

        // توهج نيوني متذبذب
        const pulse = Math.sin(time * 2) * 5 + 15;
        this.ctx.shadowBlur = pulse / this.scale;
        this.ctx.shadowColor = node.color;

        // جسم العقدة (Glassmorphism Effect)
        let gradient = this.ctx.createLinearGradient(node.x, node.y - h / 2, node.x, node.y + h / 2);
        gradient.addColorStop(0, 'rgba(25, 27, 35, 0.95)');
        gradient.addColorStop(1, 'rgba(10, 11, 14, 0.98)');

        this.ctx.fillStyle = gradient;
        this.ctx.strokeStyle = node.color;
        this.ctx.lineWidth = 2;

        this.ctx.beginPath();
        this.ctx.roundRect(node.x - w / 2, node.y - h / 2, w, h, 16);
        this.ctx.fill();
        this.ctx.stroke();

        // العنوان
        this.ctx.shadowBlur = 0;
        this.ctx.fillStyle = node.color;
        this.ctx.globalAlpha = 0.6;
        this.ctx.font = 'bold 9px Outfit';
        this.ctx.textAlign = 'center';
        this.ctx.fillText(node.title.toUpperCase(), node.x, node.y - h / 2 + 20);
        this.ctx.globalAlpha = 1.0;

        // القيمة أو محتوى المحكمة الخاص
        if (isCourt && typeof node.value === 'object') {
            this.drawCourtStats(node, w, h);
        } else {
            this.ctx.fillStyle = 'white';
            this.ctx.font = 'bold 18px Outfit';
            this.ctx.fillText(node.value, node.x, node.y + 10);
        }
    }

    drawCourtStats(node, w, h) {
        const stats = node.value || {};

        // الترتيب السيادي الثابت للقضاة الفنيين المعتمدين
        const priorityOrder = ["WaveJudge", "Oracle", "ContextProvost"];

        // استبعاد أي مكون ليس قاضياً فنياً (الصيادون ووكلاء النظام وحراس البوابة)
        const forbidden = [
            "Chronos", "SentinelX", "SovereignBank", "JudicialAuditor",
            "WhaleHunter", "WhaleHunterV2", "SonTrust", "TheSonTrustV2",
            "SovereignLight", "SovereignTitan", "RiseAndShine", "GoldenBeast"
        ];

        // جلب أسماء القضاة الموجودين في البيانات وغير موجودين في الترتيب الثابت والمحذور
        const dynamicJudges = Object.keys(stats).filter(name => !priorityOrder.includes(name) && !forbidden.includes(name));

        // القائمة النهائية (الثابت أولاً ثم الديناميكي)
        const judgesToDraw = [...priorityOrder, ...dynamicJudges].slice(0, 5); // تحديد بـ 5 كحد أقصى للمظهر

        const startY = node.y - 12;
        const rowHeight = 22;

        judgesToDraw.forEach((name, i) => {
            const data = stats[name] || { accuracy: 0 };
            const accuracy = data.accuracy || 0;
            const y = startY + (i * rowHeight);

            // اسم القاضي
            this.ctx.textAlign = 'left';
            this.ctx.fillStyle = 'rgba(255,255,255,0.8)';
            this.ctx.font = '11px Outfit';
            this.ctx.fillText(name, node.x - w / 2 + 20, y);

            // شريط الدقة (Progress Bar)
            const barW = 120;
            const barX = node.x + w / 2 - barW - 35; // ترك مساحة للنسبة

            // خلفية الشريط
            this.ctx.fillStyle = 'rgba(255,255,255,0.05)';
            this.ctx.beginPath();
            this.ctx.roundRect(barX, y - 8, barW, 6, 3);
            this.ctx.fill();

            // تعبئة الشريط (فقط إذا كان هناك دقة)
            if (accuracy > 0) {
                const fillGradient = this.ctx.createLinearGradient(barX, 0, barX + barW, 0);
                fillGradient.addColorStop(0, node.color);
                fillGradient.addColorStop(1, '#ff6b6b');

                this.ctx.fillStyle = fillGradient;
                this.ctx.beginPath();
                this.ctx.roundRect(barX, y - 8, (accuracy / 100) * barW, 6, 3);
                this.ctx.fill();
            }

            // النسبة المئوية
            this.ctx.textAlign = 'right';
            this.ctx.fillStyle = accuracy > 50 ? '#39ff14' : (accuracy > 0 ? '#ff3131' : 'rgba(255,255,255,0.2)');
            this.ctx.font = 'bold 10px Outfit';
            this.ctx.fillText(`${accuracy.toFixed(0)}%`, node.x + w / 2 - 20, y);
        });
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new ArenaCanvas('arena-canvas');
});
