"""
🏛️ Position Manager (مدير المراكز)
Tracks virtual positions from KarmaLedger pending votes.
Allows judges to monitor and exit simulated positions.
"""
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger("ArenaFlows.Court.PositionManager")


class PositionManager:
    """
    Manages virtual positions based on court recommendations.
    Provides position awareness to judges without requiring real execution.
    """
    
    def __init__(self, karma_ledger):
        self.karma = karma_ledger
        self.logger = logger
    
    def get_virtual_position(self, symbol: str, current_price: float) -> Optional[Dict[str, Any]]:
        """
        Finds the last LONG/SHORT recommendation and calculates PNL.
        This simulates having an open position based on court votes.
        
        Returns:
            dict with position details or None if no active recommendation
        """
        pending = self.karma.pending_votes
        
        # Find the last LONG or SHORT vote for this symbol
        for vote in reversed(pending):
            if vote.get('symbol') == symbol and vote.get('direction') in ['LONG', 'SHORT']:
                entry_price = vote.get('entry_price', 0)
                side = vote.get('direction')
                timestamp = vote.get('timestamp', '')
                
                if entry_price <= 0:
                    continue
                
                # Calculate PNL percentage
                if side == 'LONG':
                    pnl_pct = ((current_price - entry_price) / entry_price) * 100
                else:  # SHORT
                    pnl_pct = ((entry_price - current_price) / entry_price) * 100
                
                position = {
                    'side': side,
                    'entry_price': entry_price,
                    'current_price': current_price,
                    'percentage': round(pnl_pct, 4),
                    'entry_time': timestamp,
                    'source': 'KARMA_VIRTUAL',
                    'judge': vote.get('judge', 'Unknown')
                }
                
                self.logger.info(f"📍 Virtual Position: {side} @ ${entry_price:.2f} | PNL: {pnl_pct:.2f}%")
                return position
        
        return None
    
    def close_virtual_position(self, symbol: str, exit_price: float) -> Optional[Dict[str, Any]]:
        """
        Marks a virtual position as closed and calculates final PNL.
        Updates the karma ledger to reflect the closure.
        """
        position = self.get_virtual_position(symbol, exit_price)
        
        if position:
            # Mark position as closed in pending votes
            pending = self.karma.pending_votes
            for vote in pending:
                if (vote.get('symbol') == symbol and 
                    vote.get('direction') == position['side'] and
                    vote.get('entry_price') == position['entry_price']):
                    vote['status'] = 'CLOSED'
                    vote['exit_price'] = exit_price
                    vote['final_pnl'] = position['percentage']
                    break
            
            self.karma._save()
            
            self.logger.info(f"🏁 Position Closed: {position['side']} | Final PNL: {position['percentage']:.2f}%")
            return position
        
        return None
    
    def get_all_virtual_positions(self, symbol: str = None) -> List[Dict[str, Any]]:
        """
        Returns all active virtual positions (LONG/SHORT that are not CLOSED).
        """
        pending = self.karma.pending_votes
        positions = []
        
        for vote in pending:
            if vote.get('direction') in ['LONG', 'SHORT'] and vote.get('status') != 'CLOSED':
                if symbol is None or vote.get('symbol') == symbol:
                    positions.append({
                        'symbol': vote.get('symbol'),
                        'side': vote.get('direction'),
                        'entry_price': vote.get('entry_price'),
                        'judge': vote.get('judge'),
                        'timestamp': vote.get('timestamp')
                    })
        
        return positions
