"""Water Tank Level Simulator.

Models an overhead/home water tank hour by hour: municipal supply
windows, pump filling, household usage patterns, overflow waste and
dry-tank risk - so you can size a tank or schedule a pump smartly.
Pure standard library.
"""

from dataclasses import dataclass, field

# Typical household usage share by hour of day (0-23), sums to ~1.0.
USAGE_PROFILE = [
    0.01, 0.01, 0.01, 0.01, 0.02, 0.05, 0.10, 0.11, 0.08, 0.05,
    0.04, 0.04, 0.05, 0.04, 0.03, 0.03, 0.04, 0.05, 0.06, 0.05,
    0.04, 0.03, 0.02, 0.01,
]


@dataclass
class Tank:
    capacity_litres: float = 1000
    level_litres: float = 600
    pump_rate_lph: float = 600        # litres per hour when pump is on
    daily_usage_litres: float = 800
    supply_hours: tuple = (6, 7, 18)  # hours when municipal water flows
    low_threshold_percent: float = 15.0


@dataclass
class SimResult:
    hourly_levels: list = field(default_factory=list)  # (day, hour, level)
    overflow_litres: float = 0.0
    dry_hours: int = 0
    low_hours: int = 0
    unmet_demand_litres: float = 0.0
    pump_hours: float = 0.0

    @property
    def min_level(self):
        return min(level for _, _, level in self.hourly_levels)

    @property
    def max_level(self):
        return max(level for _, _, level in self.hourly_levels)


def simulate(tank: Tank, days: int = 7, pump_strategy: str = "auto") -> SimResult:
    """Run the simulation.

    pump_strategy:
      'auto'    - pump runs during supply hours if level < 90%
      'morning' - pump only in the first supply window
      'always'  - pump whenever supply flows (overflow-prone)
      'never'   - no pumping (see how long stored water lasts)
    """
    if pump_strategy not in ("auto", "morning", "always", "never"):
        raise ValueError(f"Unknown strategy '{pump_strategy}'")
    level = tank.level_litres
    result = SimResult()
    total_profile = sum(USAGE_PROFILE)

    for day in range(1, days + 1):
        for hour in range(24):
            usage = tank.daily_usage_litres * USAGE_PROFILE[hour] / total_profile
            inflow = 0.0
            if hour in tank.supply_hours:
                if pump_strategy == "always":
                    inflow = tank.pump_rate_lph
                elif pump_strategy == "auto" and level < 0.9 * tank.capacity_litres:
                    inflow = min(tank.pump_rate_lph,
                                 tank.capacity_litres - level + usage)
                elif pump_strategy == "morning" and hour == tank.supply_hours[0]:
                    inflow = min(tank.pump_rate_lph,
                                 tank.capacity_litres - level + usage)
            if inflow > 0:
                result.pump_hours += 1

            level += inflow - usage
            if level > tank.capacity_litres:
                result.overflow_litres += level - tank.capacity_litres
                level = tank.capacity_litres
            if level < 0:
                result.unmet_demand_litres += -level
                level = 0
            if level == 0:
                result.dry_hours += 1
            if level < tank.low_threshold_percent / 100 * tank.capacity_litres:
                result.low_hours += 1
            result.hourly_levels.append((day, hour, round(level, 1)))
    return result


def level_bar(percent: float, width: int = 30) -> str:
    filled = round(percent / 100 * width)
    return "[" + "#" * filled + "-" * (width - filled) + f"] {percent:.0f}%"


def recommend(tank: Tank, result: SimResult) -> list:
    tips = []
    if result.dry_hours:
        tips.append(f"Tank ran dry for {result.dry_hours}h - increase "
                    "capacity or add a supply window.")
    if result.overflow_litres > 50:
        tips.append(f"{result.overflow_litres:.0f}L overflowed - fit an "
                    "auto cut-off float switch.")
    if result.low_hours > 24:
        tips.append("Level often low - pump in the evening supply window too.")
    if not tips:
        tips.append("Healthy levels all week - current setup works well.")
    autonomy = tank.capacity_litres / tank.daily_usage_litres
    tips.append(f"Full tank lasts ~{autonomy:.1f} days with no supply.")
    return tips


def demo():
    tank = Tank(capacity_litres=1000, level_litres=600,
                pump_rate_lph=600, daily_usage_litres=800)
    print("Water Tank Level Simulator - demo "
          "(1000L tank, 800L/day usage, supply 6-8am & 6pm)\n")
    for strategy in ("auto", "morning", "always", "never"):
        result = simulate(tank, days=7, pump_strategy=strategy)
        print(f"Strategy '{strategy}':")
        print(f"  Level range : {result.min_level:.0f}L - {result.max_level:.0f}L "
              f"{level_bar(result.min_level / tank.capacity_litres * 100)}")
        print(f"  Dry hours   : {result.dry_hours} | Low hours: {result.low_hours} "
              f"| Overflow: {result.overflow_litres:.0f}L "
              f"| Unmet demand: {result.unmet_demand_litres:.0f}L "
              f"| Pump ran: {result.pump_hours:.0f}h")
        for tip in recommend(tank, result):
            print(f"  Tip: {tip}")
        print()

    print("Day 1 hourly levels (auto strategy):")
    result = simulate(tank, days=1, pump_strategy="auto")
    for _, hour, level in result.hourly_levels:
        print(f"  {hour:02d}:00 {level_bar(level / tank.capacity_litres * 100)} "
              f"{level:.0f}L")


if __name__ == "__main__":
    demo()
