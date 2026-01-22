import asyncio
import sqlite3
import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, field, asdict
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent

@dataclass
class LocalOrder:
    order_id: str
    symbol: str
    side: str  # BUY / SELL
    order_type: str  # LIMIT / MARKET
    price: float
    amount: float
    status: str = "PENDING"
    timestamp: datetime = field(default_factory=datetime.now)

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
    def __init__(self, name: str, bus: MessageBus, initial_balance: float = 10000.0) -> None:
        super().__init__(name, bus)
        self.db_path = "data/exchange_state.db"
        self.initial_balance_config = initial_balance
        
        # الحالة في الذاكرة (ستحمل من القاعدة)
        self.balances: Dict[str, float] = {}
        self.positions: Dict[str, float] = {}
        self.orders: List[LocalOrder] = []
        self.current_prices: Dict[str, float] = {}
        self.order_counter: int = 0
        
        self._init_db()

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
                    timestamp TEXT
                )
            """)
            # جدول المراكز (Positions)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS positions (
                    symbol TEXT PRIMARY KEY,
                    amount REAL
                )
            """)
            conn.commit()
            
    async def _load_state(self):
        """تحميل الحالة من قاعدة البيانات."""
        with sqlite3.connect(self.db_path) as conn:
            # 1. تحميل الأرصدة
            cursor = conn.execute("SELECT asset, amount FROM balances")
            rows = cursor.fetchall()
            if rows:
                self.balances = {row[0]: row[1] for row in rows}
                self.logger.info(f"💾 تم استعادة الأرصدة: {self.balances}")
                await self.emit("exchange.balance_update", {
                    "balance": self.balances,
                    "position_count": len(self.positions),
                    "timestamp": datetime.now().isoformat()
                })

            else:
                # إذا كانت القاعدة فارغة، نستخدم الرصيد الابتدائي
                self.balances = {"USDT": self.initial_balance_config}
                self._persist_balance("USDT", self.initial_balance_config)
                self.logger.info(f"🆕 قاعدة بيانات جديدة. تم تعيين الرصيد الابتدائي: {self.balances}")

            # 2. تحميل المراكز
            cursor = conn.execute("SELECT symbol, amount FROM positions")
            self.positions = {row[0]: row[1] for row in cursor.fetchall()}
            
            # 3. تحميل الطلبات المعلقة فقط (لإعادة تفعيلها)
            cursor = conn.execute("SELECT * FROM orders WHERE status = 'PENDING'")
            for row in cursor.fetchall():
                # Order columns: order_id, symbol, side, type, price, amount, status, timestamp
                order = LocalOrder(
                    order_id=row[0], symbol=row[1], side=row[2], order_type=row[3],
                    price=row[4], amount=row[5], status=row[6],
                    timestamp=datetime.fromisoformat(row[7])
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
                self.logger.info(f"🔄 تم استعادة {len(self.orders)} طلب معلق.")

    def _persist_balance(self, asset: str, amount: float):
        """حفظ الرصيد في القاعدة."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO balances (asset, amount) VALUES (?, ?)", (asset, amount))
            conn.commit()

    def _persist_position(self, symbol: str, amount: float):
        """حفظ المركز في القاعدة."""
        with sqlite3.connect(self.db_path) as conn:
            if amount == 0:
                conn.execute("DELETE FROM positions WHERE symbol = ?", (symbol,))
            else:
                conn.execute("INSERT OR REPLACE INTO positions (symbol, amount) VALUES (?, ?)", (symbol, amount))
            conn.commit()

    def _persist_order(self, order: LocalOrder):
        """حفظ أو تحديث الطلب في القاعدة."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO orders (order_id, symbol, side, type, price, amount, status, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (order.order_id, order.symbol, order.side, order.order_type, order.price, order.amount, order.status, order.timestamp.isoformat()))
            conn.commit()

    async def setup(self) -> None:
        """تهيئة الاشتراكات الخاصة بالمحاكي وتحميل الحالة."""
        await self._load_state() # تحميل الذاكرة القديمة
        
        self.subscribe("market.price_update", self.on_price_update)
        self.subscribe("trade.execute_order", self.on_execute_order)
        self.logger.info(f"🚦 المحاكي جاهز. الرصيد الحالي: {self.balances.get('USDT', 0)} USDT")
        # بث أولي للواجهة
        asyncio.create_task(self._emit_balance())

    async def on_price_update(self, event: ArenaEvent) -> None:
        """تحديث الأسعار المحلية ومحاولة مطابقة الطلبات المعلقة."""
        payload = event.payload
        symbol = payload.get("symbol")
        price = payload.get("price")
        
        if symbol and price:
            self.current_prices[symbol] = price
            await self._match_orders(symbol, price)

    async def on_execute_order(self, event: ArenaEvent) -> None:
        """استلام طلب تنفيذ من وكيل المنفذ."""
        self.order_counter += 1
        payload = event.payload
        
        order = LocalOrder(
            order_id=f"SOV-{self.order_counter}",
            symbol=payload.get("symbol"),
            side=payload.get("side"),
            order_type=payload.get("type", "MARKET"),
            price=payload.get("price", 0.0),
            amount=payload.get("amount", 0.0)
        )
        
        self._persist_order(order) # حفظ الطلب فوراً كـ PENDING
        self.logger.info(f"📝 استلام طلب: {order.side} {order.amount} {order.symbol}")
        
        if order.order_type == "MARKET":
            await self._execute_market_order(order)
        else:
            self.orders.append(order)
            self.logger.info(f"⏳ تعليق طلب LIMIT بسعر {order.price}")

    async def _execute_market_order(self, order: LocalOrder) -> None:
        """تنفيذ أمر بسعر السوق الحالي."""
        current_price = self.current_prices.get(order.symbol)
        if not current_price:
            self.logger.warn(f"⚠️ السعر غير متوفر لـ {order.symbol}، سيتم المحاولة عند التحديث القادم.")
            self.orders.append(order) # نحتفظ به حتى يأتي السعر
            return

        order.price = current_price
        await self._process_fill(order)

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
                elif (order.side == "BUY" and current_price <= order.price) or \
                     (order.side == "SELL" and current_price >= order.price):
                     await self._process_fill(order)
                     self.orders.remove(order)

    def get_total_equity(self) -> float:
        """حساب إجمالي حقوق الملكية (الرصيد + قيمة المراكز المفتوحة)."""
        equity = self.balances.get("USDT", 0.0)
        for symbol, amount in self.positions.items():
            price = self.current_prices.get(symbol, 0.0)
            equity += amount * price
        return equity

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

    async def _process_fill(self, order: LocalOrder) -> None:
        """إتمام عملية البيع والشراء وتحديث الأرصدة وقاعدة البيانات."""
        cost = order.price * order.amount
        
        if order.side == "BUY":
            if self.balances.get("USDT", 0) >= cost:
                self.balances["USDT"] -= cost
                self.positions[order.symbol] = self.positions.get(order.symbol, 0) + order.amount
                
                # حفظ التغييرات
                self._persist_balance("USDT", self.balances["USDT"])
                self._persist_position(order.symbol, self.positions[order.symbol])
                
                order.status = "FILLED"
                self._persist_order(order)
                
                self.logger.info(f"✅ تم تنفيذ الشراء: {order.amount} {order.symbol} @ {order.price}")
            else:
                self.logger.error("❌ فشل التنفيذ: رصيد غير كافٍ")
                order.status = "REJECTED"
                self._persist_order(order)
        
        elif order.side == "SELL":
            if self.positions.get(order.symbol, 0) >= order.amount:
                current_pos = self.positions[order.symbol]
                new_pos = current_pos - order.amount
                
                self.balances["USDT"] += cost
                self.positions[order.symbol] = new_pos
                
                # حفظ التغييرات
                self._persist_balance("USDT", self.balances["USDT"])
                self._persist_position(order.symbol, new_pos)
                
                order.status = "FILLED"
                self._persist_order(order)
                
                self.logger.info(f"✅ تم تنفيذ البيع: {order.amount} {order.symbol} @ {order.price}")
            else:
                self.logger.error("❌ فشل التنفيذ: لا توجد مراكز كافية للبيع")
                order.status = "REJECTED"
                self._persist_order(order)

        # إرسال تأكيد التنفيذ عبر الناقل مع تحديث حقوق الملكية
        await self.emit("trade.order_status", {
            "order_id": order.order_id,
            "status": order.status,
            "symbol": order.symbol,
            "side": order.side,
            "price": order.price,
            "amount": order.amount,
            "balances": self.balances,
            "positions": self.positions,
            "total_equity": self.get_total_equity()
        })
        print("balance sexy", self.balances, self.positions)
        # بث تحديث الرصيد والصفقات للواجهة (Canvas)
        await self._emit_balance()

    async def _emit_balance(self):
        """بث الحالة المالية الحالية للواجهة."""
        total_balance = self.balances.get("USDT", 0.0)
        # عدد الصفقات المفتوحة (المراكز التي تحتوي على قيم غير صفرية)
        active_trades = len([s for s, a in self.positions.items() if abs(a) > 1e-10])
        print("balance_update sexy", total_balance, active_trades)
        await self.emit("exchange.balance_update", {
            "balance": total_balance,
            "position_count": active_trades,
            "timestamp": datetime.now().isoformat()
        })

