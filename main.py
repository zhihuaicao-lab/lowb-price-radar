"""lowb-price-radar: AI 订阅卡网比价 + API 中转站可用率监控（离线示例）"""
import random
from dataclasses import dataclass, field
from datetime import date, timedelta


@dataclass
class Offer:
    vendor: str
    price: float
    in_stock: bool = True


@dataclass
class Product:
    name: str
    offers: list = field(default_factory=list)
    history: dict = field(default_factory=dict)

    def cheapest(self):
        live = [o for o in self.offers if o.in_stock]
        return min(live, key=lambda o: o.price) if live else None

    def record(self, day):
        best = self.cheapest()
        if best:
            self.history[day.isoformat()] = best.price

    def trend(self):
        pts = list(self.history.values())
        return round(pts[-1] - pts[0], 2) if len(pts) > 1 else 0.0


class RelayMonitor:
    def __init__(self, endpoints):
        self.endpoints = endpoints

    def probe(self):
        return {e: round(random.uniform(0.85, 1.0), 3) for e in self.endpoints}


def main():
    products = [
        Product("ChatGPT Plus", [Offer("shopA", 19.9), Offer("shopB", 18.5, False), Offer("shopC", 21.0)]),
        Product("Claude Pro", [Offer("shopA", 24.0), Offer("shopB", 22.9), Offer("shopD", 20.8, False)]),
    ]

    for i in range(90):
        day = date.today() - timedelta(days=89 - i)
        for p in products:
            for o in p.offers:
                if random.random() < 0.4:
                    o.price = round(o.price * random.uniform(0.98, 1.02), 2)
            p.record(day)

    print("=== 有货最低价 (90 天) ===")
    for p in products:
        best = p.cheapest()
        print(f"{p.name:<14} {best.vendor:<6} ${best.price:<6} 90d趋势 {p.trend():+.2f}")

    print("\n=== API 中转站可用率 ===")
    relays = ["relay.alpha", "relay.beta", "relay.gamma"]
    for name, rate in RelayMonitor(relays).probe().items():
        print(f"{name:<14} uptime {rate:.1%}")


if __name__ == "__main__":
    main()
