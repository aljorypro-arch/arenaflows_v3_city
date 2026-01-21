import random
import logging
from typing import Dict, List, Any
import pandas as pd
from src.lab.lab_engine import LabEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SovereignForge")

class Gene:
    """Represents a single optimizable parameter."""
    def __init__(self, name: str, min_val: int, max_val: int):
        self.name = name
        self.min_val = min_val
        self.max_val = max_val

    def spawn(self) -> int:
        return random.randint(self.min_val, self.max_val)

class SovereignForge:
    """
    ⚒️ The Sovereign Forge
    Genetic Strategy Optimizer.
    """
    def __init__(self, df: pd.DataFrame, population_size: int = 20):
        self.engine = LabEngine(df)
        self.pop_size = population_size
        self.genes = [
            Gene("ema_fast", 5, 25),
            Gene("ema_slow", 25, 100),
            Gene("trend_gate", 50, 200),
            Gene("rsi_buy_max", 55, 80),
            Gene("rsi_sell_min", 20, 45)
        ]
        self.population = []
        self.generation = 1

    def _create_individual(self) -> Dict[str, Any]:
        """Creates a random genome."""
        genome = {g.name: g.spawn() for g in self.genes}
        # Constraint: Fast < Slow
        if genome["ema_fast"] >= genome["ema_slow"]:
            genome["ema_fast"] = max(5, genome["ema_slow"] - 5)
        return genome

    def _fitness_function(self, genome: Dict[str, Any]) -> float:
        """
        Calculates fitness based on PnL simulation.
        Uses LabEngine for vectorized speed.
        """
        signals = self.engine.run_dynamic_sovereign_titan(genome)
        
        if not signals: return -100.0
        
        # Simple Backtest Logic
        balance = 10000.0
        position = 0
        entry_price = 0.0
        trades = 0
        wins = 0
        
        for sig in signals:
            price = sig["price"]
            action = sig["action"]
            
            if action == "BUY" and position == 0:
                position = balance / price
                entry_price = price
                balance = 0
                trades += 1
                
            elif action == "SELL" and position > 0:
                pnl = (price - entry_price) * position
                balance = position * price
                if pnl > 0: wins += 1
                position = 0
        
        # Close open position
        if position > 0:
            current_price = self.engine.df.iloc[-1]['close']
            balance = position * current_price

        # Fitness Score: Total Return * Win Rate
        total_return = (balance - 10000) / 10000 * 100
        win_rate = (wins / trades) if trades > 0 else 0
        
        # Penalize inactivity
        if trades < 5: return -50.0
        
        score = total_return + (win_rate * 20)
        return score

    def evolve(self, generations: int = 5):
        """Runs the evolutionary loop."""
        # Genesis
        self.population = [self._create_individual() for _ in range(self.pop_size)]
        
        for g in range(generations):
            logger.info(f"🧬 Generation {g+1}/{generations} Evolving...")
            
            # 1. Evaluate
            scores = []
            for genome in self.population:
                score = self._fitness_function(genome)
                scores.append((score, genome))
            
            # Sort by fitness (Descending)
            scores.sort(key=lambda x: x[0], reverse=True)
            best_genome = scores[0][1]
            best_score = scores[0][0]
            
            logger.info(f"   🏆 Best of Gen {g+1}: {best_genome} | Score: {best_score:.2f}")
            
            # 2. Select Elites (Top 20%)
            elite_count = int(self.pop_size * 0.2)
            elites = [x[1] for x in scores[:elite_count]]
            
            # 3. Breed & Mutate
            new_pop = elites[:] # Keep elites
            while len(new_pop) < self.pop_size:
                p1 = random.choice(elites)
                p2 = random.choice(elites)
                child = self._crossover(p1, p2)
                child = self._mutate(child)
                new_pop.append(child)
                
            self.population = new_pop

        return scores[0][1]

    def _crossover(self, p1: Dict, p2: Dict) -> Dict:
        """Uniform Crossover."""
        child = {}
        for key in p1:
            child[key] = p1[key] if random.random() > 0.5 else p2[key]
        
        # Maintain constraints
        if child["ema_fast"] >= child["ema_slow"]:
             child["ema_fast"] = max(5, child["ema_slow"] - 5)
        return child

    def _mutate(self, genome: Dict) -> Dict:
        """Random Mutation."""
        if random.random() < 0.2: # 20% Mutation Chance
            gene_name = random.choice(list(genome.keys()))
            # Find gene definition
            gene_def = next(g for g in self.genes if g.name == gene_name)
            genome[gene_name] = gene_def.spawn()
        return genome
