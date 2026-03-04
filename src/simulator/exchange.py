import asyncio
import sqlite3
import os
import json
import random
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, field, asdict
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
import logging


logger = logging.getLogger("SovereignExchange")

# استيراد إعدادات الرافعة المالية
try:
    from config_sovereign import LEVERAGE
except ImportError:
    LEVERAGE = 10 # القيمة الافتراضية إذا لم يوجد config

@dataclass
class LocalOrder:
    order_id: str
    symbol: str
    side: str  # LONG / SHORT / EXIT
    order_type: str  # LIMIT / MARKET
    price: float
    amount: float
    status: str = "PENDING"
    timestamp: datetime = field(default_factory=datetime.now)
    pnl: float = 0.0

    def to_dict(self):
        d = asdict(self)
        d['timestamp'] = d['timestamp'].isoformat()
        return d

    @staticmethod
    def from_dict(d):
        d['timestamp'] = datetime.fromisoformat(d['timestamp'])
        return LocalOrder(**d)

class SovereignExchange(BaseAgent):
    """
    المحاكي السيادي (Sovereign Simulator) - الإصدار المحصن (Hardened).
    يحاكي سلوك المنصة وينفذ الطلبات محلياً مع ذاكرة دائمة (SQLite).
    """
    def __init__(self, name: str, version: str, bus: MessageBus, initial_balance: float = 10000.0, silent_mode: bool = False, deferred_db_recording: bool = False) -> None:
        super().__init__(name='VirtualExchange', version="V1.0", bus = bus )
        self.db_path = "data/exchange_state.db"
        self.initial_balance_config = initial_balance
        self.silent_mode = silent_mode
        self.deferred_db_recording = deferred_db_recording
        
        # قوائم للأرشفة المؤجلة في الذاكرة
        self._deferred_orders = []
        self._deferred_balances = {}
        self._deferred_positions = {}
        
        # Trading Configuration
        self.slippage_enabled = True
        self.slippage_range = 0.0005  # ±0.05% slippage
        self.fee_rate = 0.0004  # 0.04% fee (Binance Futures standard)
        self.leverage = 10 # الرافعة المالية من config
        
        # الحالة في الذاكرة (ستحمل من القاعدة)
        self.balances: Dict[str, float] = {}
        self.positions: Dict[str, float] = {}
        self.position_stops: Dict[str, Dict[str, float]] = {}  # {symbol: {sl: 0, tp: 0}}
        self.entry_prices: Dict[str, float] = {}
        self.orders: List[LocalOrder] = []
        self.current_prices: Dict[str, float] = {}
        self.order_counter: int = 0
        
        
        self._init_db()

    async def reset(self, initial_usdt: float = 5000.0):
        """إعادة تعيين الحالة في الذاكرة وفي قاعدة البيانات."""
        self.balances = {"USDT": initial_usdt}
        self.positions = {}      # symbol -> amount
        self.entry_prices = {}   # symbol -> average entry price
        self.position_stops = {} # symbol -> {"sl": 0, "tp": 0}
        self.orders = []
        self._reset_db(initial_usdt)
        logger.info(f"♻️ تم إعادة تعيين المحاكي | الرصيد المبدئي: {initial_usdt} USDT")
        
        # بث تحديث الرصيد فوراً للنظام
        await self.emit("exchange.balance_update", {
            "balance": self.balances,
            "position_count": 0,
            "timestamp": datetime.now().isoformat()
        })

    def _reset_db(self, initial_usdt: float):
        """تصفير جداول قاعدة البيانات بالكامل."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM orders")
            conn.execute("DELETE FROM positions")
            conn.execute("DELETE FROM balances")
            conn.execute("INSERT INTO balances (asset, amount) VALUES (?, ?)", ("USDT", initial_usdt))
            conn.commit()
        logger.warning(f"🧹 تم تطهير قاعدة بيانات المحاكي وإعادة الرصيد إلى {initial_usdt} USDT")

    def _init_db(self):
        """تهيئة قاعدة البيانات والجداول."""
        os.makedirs("data", exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            # جدول الأرصدة
            conn.execute("""
                CREATE TABLE IF NOT EXISTS balances (
                    asset TEXT PRIMARY KEY,
                    amount REAL
                )
            """)
            # جدول الطلبات
            conn.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    symbol TEXT,
                    side TEXT,
                    type TEXT,
                    price REAL,
                    amount REAL,
                    status TEXT,
                    timestamp TEXT,
                    pnl REAL DEFAULT 0
                )
            """)
            # جدول المراكز (Positions)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS positions (
                    symbol TEXT PRIMARY KEY,
                    amount REAL,
                    entry_price REAL DEFAULT 0,
                    stop_loss REAL,
                    take_profit REAL
                )
            """)
            
            # 🛡️ الهجرة التلقائية (Migration): إضافة الأعمدة إذا كانت مفقودة من نسخ قديمة
            try:
                conn.execute("ALTER TABLE orders ADD COLUMN pnl REAL DEFAULT 0")
            except sqlite3.OperationalError: pass

            try:
                conn.execute("ALTER TABLE positions ADD COLUMN entry_price REAL DEFAULT 0")
            except sqlite3.OperationalError: pass
            
            try:
                conn.execute("ALTER TABLE positions ADD COLUMN stop_loss REAL")
            except sqlite3.OperationalError: pass
            
            try:
                conn.execute("ALTER TABLE positions ADD COLUMN take_profit REAL")
            except sqlite3.OperationalError: pass

            conn.commit()
            
    async def _load_state(self):
        """تحميل الحالة من قاعدة البيانات."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 1. تحميل الأرصدة
            cursor.execute("SELECT asset, amount FROM balances")
            rows = cursor.fetchall()
            if rows:
                self.balances = {row[0]: row[1] for row in rows}
                logger.info(f"💾 تم استعادة الأرصدة: {self.balances}")
            else:
                # إذا كانت القاعدة فارغة، نستخدم الرصيد الابتدائي
                self.balances = {"USDT": self.initial_balance_config}
                self._persist_balance("USDT", self.initial_balance_config)
                logger.info(f"🆕 قاعدة بيانات جديدة. تم تعيين الرصيد الابتدائي: {self.balances}")

            # 2. تحميل المراكز وأسعار الدخول
            cursor.execute("SELECT symbol, amount, entry_price, stop_loss, take_profit FROM positions")
            for symbol, amount, entry_price, sl, tp in cursor.fetchall():
                self.positions[symbol] = amount
                self.entry_prices[symbol] = entry_price
                if sl or tp:
                    self.position_stops[symbol] = {"stop_loss": sl, "take_profit": tp}
            
            # 3. تحميل الطلبات المعلقة فقط (لإعادة تفعيلها)
            cursor.execute("SELECT * FROM orders WHERE status = 'PENDING'")
            for row in cursor.fetchall():
                # Order columns: order_id, symbol, side, type, price, amount, status, timestamp, pnl
                order = LocalOrder(
                    order_id=row[0], symbol=row[1], side=row[2], order_type=row[3],
                    price=row[4], amount=row[5], status=row[6],
                    timestamp=datetime.fromisoformat(row[7]), pnl=row[8] if len(row) > 8 else 0.0
                )
                self.orders.append(order)
                # تحديث العداد
                try:
                    num_id = int(order.order_id.split("-")[1])
                    if num_id > self.order_counter:
                        self.order_counter = num_id
                except:
                    pass
            
            if self.orders:
                logger.info(f"🔄 تم استعادة {len(self.orders)} طلب معلق.")

            # بث تحديث الأرصدة للنظام
            await self.emit("exchange.balance_update", {
                "balance": self.balances,
                "position_count": len(self.positions),
                "timestamp": datetime.now().isoformat()
            })


    def _persist_balance(self, asset: str, amount: float):
        """حفظ الرصيد في القاعدة."""
        if self.silent_mode:
            return
            
        if self.deferred_db_recording:
            self._deferred_balances[asset] = amount
            return

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO balances (asset, amount) VALUES (?, ?)", (asset, amount))
            conn.commit()

    def _persist_position(self, symbol: str, amount: float, entry_price: float, stop_loss: float = None, take_profit: float = None):
        """حفظ المركز في القاعدة مع SL/TP وسعر الدخول."""
        if self.silent_mode:
            self.entry_prices[symbol] = entry_price
            if stop_loss or take_profit:
                 self.position_stops[symbol] = {'stop_loss': stop_loss, 'take_profit': take_profit}
            if amount == 0:
                if symbol in self.position_stops: del self.position_stops[symbol]
                if symbol in self.entry_prices: del self.entry_prices[symbol]
            return

        if self.deferred_db_recording:
            self.entry_prices[symbol] = entry_price
            if stop_loss or take_profit:
                 self.position_stops[symbol] = {'stop_loss': stop_loss, 'take_profit': take_profit}
            if amount == 0:
                if symbol in self.position_stops: del self.position_stops[symbol]
                if symbol in self.entry_prices: del self.entry_prices[symbol]
                self._deferred_positions[symbol] = None # Mark for deletion
            else:
                self._deferred_positions[symbol] = (amount, entry_price, stop_loss, take_profit)
            return

        with sqlite3.connect(self.db_path) as conn:
            if amount == 0:
                conn.execute("DELETE FROM positions WHERE symbol = ?", (symbol,))
                if symbol in self.position_stops:
                    del self.position_stops[symbol]
                if symbol in self.entry_prices:
                    del self.entry_prices[symbol]
            else:
                conn.execute("""INSERT OR REPLACE INTO positions (symbol, amount, entry_price, stop_loss, take_profit) 
                               VALUES (?, ?, ?, ?, ?)""", (symbol, amount, entry_price, stop_loss, take_profit))
                if stop_loss or take_profit:
                    self.position_stops[symbol] = {'stop_loss': stop_loss, 'take_profit': take_profit}
                self.entry_prices[symbol] = entry_price
            conn.commit()

    def _persist_order(self, order: LocalOrder):
        """حفظ أو تحديث الطلب في القاعدة."""
        if self.silent_mode:
            return
            
        if self.deferred_db_recording:
            # تحديث الطلب في الذاكرة (بحث عن الطلب القديم واستبداله)
            for i, existing_order in enumerate(self._deferred_orders):
                if existing_order[0] == order.order_id:
                    self._deferred_orders[i] = (order.order_id, order.symbol, order.side, order.order_type, order.price, order.amount, order.status, order.timestamp.isoformat(), order.pnl)
                    return
            # إذا لم يكن موجوداً، نضيفه
            self._deferred_orders.append((order.order_id, order.symbol, order.side, order.order_type, order.price, order.amount, order.status, order.timestamp.isoformat(), order.pnl))
            return

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO orders (order_id, symbol, side, type, price, amount, status, timestamp, pnl)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (order.order_id, order.symbol, order.side, order.order_type, order.price, order.amount, order.status, order.timestamp.isoformat(), order.pnl))
            conn.commit()

    def flush_deferred_data(self):
        """ضخ البيانات المتراكمة في الذاكرة إلى قاعدة البيانات دفعة واحدة."""
        if not self.deferred_db_recording:
            return
            
        import time
        t0 = time.time()
        logger.info(f"💾 صب بيانات المحاكي في قاعدة البيانات (Deferred Sync)...")
        
        with sqlite3.connect(self.db_path) as conn:
            # 1. تحديث الأرصدة
            if self._deferred_balances:
                balance_data = [(asset, amount) for asset, amount in self._deferred_balances.items()]
                conn.executemany("INSERT OR REPLACE INTO balances (asset, amount) VALUES (?, ?)", balance_data)
                
            # 2. تحديث المراكز (Positions)
            if self._deferred_positions:
                pos_inserts = []
                for symbol, data in self._deferred_positions.items():
                    if data is None:
                        conn.execute("DELETE FROM positions WHERE symbol = ?", (symbol,))
                    else:
                        amount, entry_price, sl, tp = data
                        pos_inserts.append((symbol, amount, entry_price, sl, tp))
                
                if pos_inserts:
                    conn.executemany("""INSERT OR REPLACE INTO positions (symbol, amount, entry_price, stop_loss, take_profit) 
                                        VALUES (?, ?, ?, ?, ?)""", pos_inserts)
                                        
            # 3. إدراج جميع الطلبات دفعة واحدة
            if self._deferred_orders:
                conn.executemany("""
                    INSERT OR REPLACE INTO orders (order_id, symbol, side, type, price, amount, status, timestamp, pnl)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, self._deferred_orders)
                
            conn.commit()
            
        # تفريغ الذاكرة المؤقتة
        orders_count = len(self._deferred_orders)
        self._deferred_balances.clear()
        self._deferred_positions.clear()
        self._deferred_orders.clear()
        
        t1 = time.time()
        logger.info(f"✅ اكتمل ترحيل {orders_count} طلب للمحاكي خلال {t1-t0:.2f} ثانية.")

    def get_buying_power(self) -> float:
        """حساب القوة الشرائية مع الرافعة المالية."""
        usdt_balance = self.balances.get("USDT", 0.0)
        buying_power = usdt_balance * self.leverage
        return buying_power
    
    def calculate_position_size(self, symbol: str, entry_price: float, risk_percentage: float = 1.0) -> float:
        """
        حساب حجم الصفقة بناءً على الرافعة والمخاطرة.
        
        Args:
            symbol: رمز العملة
            entry_price: سعر الدخول
            risk_percentage: نسبة المخاطرة من الرصيد (default 1%)
        
        Returns:
            حجم الصفقة (quantity)
        """
        usdt_balance = self.balances.get("USDT", 0.0)
        risk_amount = usdt_balance * (risk_percentage / 100.0)
        buying_power = self.get_buying_power()
        
        # حساب الكمية: (المبلغ المخاطر * الرافعة) / سعر الدخول
        quantity = (risk_amount * self.leverage) / entry_price
        
        # التأكد من عدم تجاوز القوة الشرائية
        max_quantity = buying_power / entry_price
        quantity = min(quantity, max_quantity)
        
        return quantity

    async def setup(self) -> None:
        """تهيئة الاشتراكات الخاصة بالمحاكي وتحميل الحالة."""
        await self._load_state() # تحميل الذاكرة القديمة
        
        self.subscribe("market.price_update", self.on_price_update)
        self.subscribe("market.ohlcv", self.on_ohlcv_update)
        self.subscribe("trade.execute_order", self.on_execute_order)
        
        usdt_balance = self.balances.get('USDT', 0)
        buying_power = self.get_buying_power()
        
        logger.info(f"🚦 المحاكي جاهز | الرصيد: {usdt_balance} USDT | الرافعة: {self.leverage}x | القوة الشرائية: {buying_power} USDT")
        # بث أولي للواجهة
        asyncio.create_task(self._emit_balance())

    async def on_price_update(self, event: ArenaEvent) -> None:
        """تحديث الأسعار المحلية ومحاولة مطابقة الطلبات المعلقة."""
        payload = event.payload
        symbol = payload.get("symbol")
        price = payload.get("price")
        
        if symbol and price:
            self.current_prices[symbol] = price
            # فحص SL/TP تلقائياً
            await self._check_stop_loss_take_profit(symbol, price)
            await self._match_orders(symbol, price)

    async def on_ohlcv_update(self, event: ArenaEvent) -> None:
        """استخلاص السعر من تحديثات الشموع لضمان المزامنة."""
        payload = event.payload
        symbol = payload.get("symbol")
        price = payload.get("close") # نستخدم سعر الإغلاق اللحظي
        
        if symbol and price:
            self.current_prices[symbol] = price
            # ملاحظة: نقوم بمطابقة الأوامر فوراً عند وصول السعر
            await self._match_orders(symbol, price)

    async def on_execute_order(self, event: ArenaEvent) -> None:
        """استلام طلب تنفيذ من وكيل المنفذ وتوجيهه لإنشاء الطلب."""
        payload = event.payload
        logger.info(f"🚀 New order received: {payload}")
        await self.create_order(
            symbol=payload.get("symbol"),
            side=payload.get("side"),
            type=payload.get("type", "MARKET"),
            amount=payload.get("amount", 0.0),
            price=payload.get("price"),
            stop_loss=payload.get("stop_loss"),
            take_profit=payload.get("take_profit")
        )

    async def create_order(self, symbol: str, type: str, side: str, amount: float, price: float = None, stop_loss: float = None, take_profit: float = None) -> Dict[str, Any]:
        """
        إنشاء طلب جديد مع دعم مصطلحات Binance Futures:
        - LONG = فتح/إضافة مركز شراء
        - SHORT = فتح/إضافة مركز بيع
        - EXIT = إغلاق المركز الحالي
        """
        # بدلاً من:
        # target_side = side.upper()

        # نستخدم الخرائط السيادية:
        side_map = {"BUY": "LONG", "SELL": "SHORT", "EXIT": "EXIT", "LONG": "LONG", "SHORT": "SHORT"}
        target_side = side_map.get(side.upper(), side.upper())

        
        # منطق الخروج الموحد (Unified EXIT Logic)
        if target_side == 'EXIT':
            current_pos = self.positions.get(symbol, 0)
            if abs(current_pos) > 1e-10:
                amount = abs(current_pos)
            else:
                logger.warning(f"⚠️ محاولة EXIT لـ {symbol} ولكن لا يوجد مركز مفتوح.")
                return {"status": "REJECTED", "reason": "No position to exit"}

        self.order_counter += 1
        order_id = f"SOV-{self.order_counter}"
        
        order = LocalOrder(
            order_id=order_id,
            symbol=symbol,
            order_type=type.upper(),
            side=target_side,
            price=price if price else self.current_prices.get(symbol, 0),
            amount=amount
        )
        
        self._persist_order(order) # حفظ الطلب فوراً كـ PENDING
        logger.info(f"📝 استلام طلب: {order.side} {order.amount} {order.symbol}")
        
        if order.order_type == "MARKET":
            await self._execute_market_order(order, stop_loss, take_profit)
        else:
            self.orders.append(order)
            logger.info(f"⏳ تعليق طلب LIMIT بسعر {order.price}")
            
        return {"status": "SUCCESS", "order_id": order_id} # Return ID for sync logic

    async def _execute_market_order(self, order: LocalOrder, stop_loss: float = None, take_profit: float = None) -> None:
        """تنفيذ أمر بسعر السوق الحالي."""
        current_price = self.current_prices.get(order.symbol)
        if not current_price:
            logger.warn(f"⚠️ السعر غير متوفر لـ {order.symbol}، سيتم المحاولة عند التحديث القادم.")
            self.orders.append(order) # نحتفظ به حتى يأتي السعر
            return

        order.price = current_price
        await self._process_fill(order, stop_loss, take_profit)

    async def _check_stop_loss_take_profit(self, symbol: str, current_price: float) -> None:
        """فحص SL/TP وإغلاق المراكز تلقائياً."""
        if symbol not in self.position_stops or symbol not in self.positions:
            return
        
        position_amount = self.positions.get(symbol, 0)
        if position_amount == 0:
            return
        
        stops = self.position_stops[symbol]
        sl = stops.get('stop_loss')
        tp = stops.get('take_profit')
        
        should_close = False
        reason = ""
        
        # فحص Stop Loss
        if sl and current_price <= sl:
            should_close = True
            reason = f"Stop Loss triggered @ {current_price} (SL: {sl})"
        
        # فحص Take Profit
        elif tp and current_price >= tp:
            should_close = True
            reason = f"Take Profit triggered @ {current_price} (TP: {tp})"
        
        if should_close:
            # إنشاء أمر إغلاق تلقائي
            self.order_counter += 1
            close_order = LocalOrder(
                order_id=f"SOV-{self.order_counter}-AUTO",
                symbol=symbol,
                side="SELL",  # إغلاق المركز
                order_type="MARKET",
                price=current_price,
                amount=abs(position_amount)
            )
            
            logger.info(f"🎯 {reason}")
            await self._process_fill(close_order)

    async def _match_orders(self, symbol: str, current_price: float) -> None:
        """مطابقة طلبات LIMIT المعلقة مع السعر الجديد."""
        # نستخدم نسخة من القائمة لتجنب مشاكل التعديل أثناء الدوران
        for order in list(self.orders): 
            if order.status == "PENDING" and order.symbol == symbol:
                if order.order_type == "MARKET":
                     # Market orders waiting for price
                     order.price = current_price
                     await self._process_fill(order)
                     self.orders.remove(order)
                elif (order.side == "LONG" and current_price <= order.price) or \
                     (order.side == "SHORT" and current_price >= order.price):
                     await self._process_fill(order)
                     self.orders.remove(order)

    def get_total_equity(self) -> float:
        """حساب إجمالي حقوق الملكية (الرصيد + الأرباح/الخسائر غير المحققة)."""
        equity = self.balances.get("USDT", 0.0)
        for symbol, amount in self.positions.items():
            if abs(amount) > 1e-10:
                current_price = self.current_prices.get(symbol, 0.0)
                entry_price = self.entry_prices.get(symbol, 0.0)
                if amount > 0: # LONG
                    pnl = (current_price - entry_price) * amount
                else: # SHORT
                    pnl = (entry_price - current_price) * abs(amount)
                equity += pnl
        return equity

    def get_position(self, symbol: str) -> Dict[str, Any]:
        """الحصول على تفاصيل المركز لرمز معين."""
        amount = self.positions.get(symbol, 0.0)
        return {
            "symbol": symbol,
            "side": "LONG" if amount > 1e-10 else "SHORT" if amount < -1e-10 else "NONE",
            "amount": abs(amount),
            "entry_price": self.entry_prices.get(symbol, 0.0)
        }

    def generate_detailed_report(self) -> Dict[str, Any]:
        """توليد تقرير أداء مفصل."""
        initial_usdt = self.initial_balance_config # تقريبي، الأدق حسابه من سجل الإيداعات إذا تطور النظام
        current_equity = self.get_total_equity()
        
        # يمكننا الآن عد الطلبات المنفذة من قاعدة البيانات بدقة أكبر مستقبلاً
        total_trades = len([o for o in self.orders if o.status == "FILLED"]) # هذا يعد المعلقة في الذاكرة فقط، سنطوره لاحقاً
        # للتوافق الحالي، نعد المملوء في الذاكرة + يمكننا الاستعلام من الـ DB
        
        return {
            "initial_balance": initial_usdt,
            "current_equity": current_equity,
            "total_pnl": current_equity - initial_usdt,
            "pnl_percentage": ((current_equity - initial_usdt) / initial_usdt) * 100 if initial_usdt else 0,
            "positions": self.positions,
            "remaining_usdt": self.balances.get("USDT", 0.0)
        }

    async def _process_fill(self, order: LocalOrder, stop_loss: float = None, take_profit: float = None) -> None:
        """إتمام عملية البيع والشراء وتحديث الأرصدة وقاعدة البيانات."""
        # تطبيق Slippage على أوامر MARKET
        execution_price = order.price
        if order.order_type == "MARKET" and self.slippage_enabled:
            slippage = random.uniform(-self.slippage_range, self.slippage_range)
            execution_price = order.price * (1 + slippage)
            if slippage != 0:
                logger.debug(f"📊 Slippage: {slippage*100:.3f}% | Price: {order.price:.2f} → {execution_price:.2f}")
        
        cost = execution_price * order.amount
        fee = cost * self.fee_rate  # حساب الرسوم
        
        if order.side == "LONG":
            total_cost = cost + fee
            buying_power = self.balances.get("USDT", 0) * self.leverage
            
            if buying_power >= total_cost:
                # Futures Logic: Deduct fees only, margin is tracked via positions
                self.balances["USDT"] -= fee
                
                # Update Average Entry Price
                current_amount = self.positions.get(order.symbol, 0)
                if current_amount > 0:
                    old_cost = current_amount * self.entry_prices.get(order.symbol, 0)
                    new_cost = order.amount * execution_price
                    self.entry_prices[order.symbol] = (old_cost + new_cost) / (current_amount + order.amount)
                elif current_amount < 0:
                    # Closing/Reducing a SHORT position
                    realized_pnl = (self.entry_prices[order.symbol] - execution_price) * min(order.amount, abs(current_amount))
                    self.balances["USDT"] += realized_pnl
                    # Update position logic remains below
                    self.entry_prices[order.symbol] = execution_price if (order.amount > abs(current_amount)) else self.entry_prices[order.symbol]
                else:
                    self.entry_prices[order.symbol] = execution_price

                self.positions[order.symbol] = current_amount + order.amount
                
                # Persist changes
                self._persist_balance("USDT", self.balances["USDT"])
                self._persist_position(order.symbol, self.positions[order.symbol], self.entry_prices[order.symbol], stop_loss, take_profit)
                
                order.status = "FILLED"
                order.price = execution_price
                order.pnl = 0
                self._persist_order(order)
                
                logger.info(f"✅ Executed LONG: {order.amount} {order.symbol} @ {execution_price:.2f} | Fee: {fee:.2f} USDT")
            else:
                logger.error("❌ Execution Failed: Insufficient Buying Power")
                order.status = "REJECTED"
                self._persist_order(order)
        
        elif order.side == "SHORT":
            current_amount = self.positions.get(order.symbol, 0)
            fee = (execution_price * order.amount) * self.fee_rate
            
            # If closing/reducing a LONG position
            if current_amount > 0:
                entry_price = self.entry_prices.get(order.symbol, 0)
                realized_pnl = (execution_price - entry_price) * min(order.amount, current_amount)
                self.balances["USDT"] += realized_pnl - fee
                self.positions[order.symbol] = current_amount - order.amount
                if self.positions[order.symbol] <= 0: self.entry_prices[order.symbol] = 0
                logger.info(f"✅ Executed SHORT (Close/Reduce Long): {order.amount} {order.symbol} @ {execution_price:.2f} | PNL: {realized_pnl:+.2f}")
            else:
                # Opening or adding to a SHORT position
                self.balances["USDT"] -= fee
                self.positions[order.symbol] = current_amount - order.amount
                # Update entry price for short
                if current_amount < 0:
                    old_cost = abs(current_amount) * self.entry_prices.get(order.symbol, 0)
                    new_cost = order.amount * execution_price
                    self.entry_prices[order.symbol] = (old_cost + new_cost) / (abs(current_amount) + order.amount)
                else:
                    self.entry_prices[order.symbol] = execution_price
                logger.info(f"✅ Executed SHORT (Open/Add Short): {order.amount} {order.symbol} @ {execution_price:.2f}")

            self._persist_balance("USDT", self.balances["USDT"])
            self._persist_position(order.symbol, self.positions[order.symbol], self.entry_prices.get(order.symbol, 0))
            order.status = "FILLED"
            self._persist_order(order)

        elif order.side == "EXIT":
            # Sovereign Unified Exit
            current_amount = self.positions.get(order.symbol, 0)
            entry_price = self.entry_prices.get(order.symbol, 0)
            
            if abs(current_amount) < 1e-10:
                logger.error(f"❌ EXIT Failed: No position for {order.symbol}")
                order.status = "REJECTED"
                self._persist_order(order)
                return

            # Calc PnL
            if current_amount > 0: # LONG
                realized_pnl = (execution_price - entry_price) * current_amount
            else: # SHORT
                realized_pnl = (entry_price - execution_price) * abs(current_amount)

            self.balances["USDT"] += realized_pnl - fee
            self.positions[order.symbol] = 0
            self.entry_prices[order.symbol] = 0
            
            self._persist_balance("USDT", self.balances["USDT"])
            self._persist_position(order.symbol, 0, 0)
            
            order.status = "FILLED"
            order.price = execution_price
            order.pnl = realized_pnl
            self._persist_order(order)
            
            logger.info(f"🏁 EXIT Successful: {order.symbol} | PNL: {realized_pnl:+.2f} USDT")

        # إرسال تأكيد التنفيذ عبر الناقل مع تحديث حقوق الملكية
        await self.emit("trade.order_status", {
            "order_id": order.order_id,
            "status": order.status,
            "symbol": order.symbol,
            "side": order.side,
            "price": order.price,
            "amount": order.amount,
            "pnl": getattr(order, 'pnl', 0),
            "balances": self.balances,
            "positions": self.positions,
            "total_equity": self.get_total_equity()
        })
        print(" balance sexy", self.balances, self.positions)
        # بث تحديث الرصيد والصفقات للواجهة (Canvas)
        await self._emit_balance()

    async def _emit_balance(self):
        """بث الحالة المالية الحالية للواجهة."""
        total_balance = self.balances.get("USDT", 0.0)
        # عدد الصفقات المفتوحة (المراكز التي تحتوي على قيم غير صفرية)
        active_trades = len([s for s, a in self.positions.items() if abs(a) > 1e-10])
        await self.emit("exchange.balance_update", {
            "balance": total_balance,
            "position_count": active_trades,
            "timestamp": datetime.now().isoformat()
        })
