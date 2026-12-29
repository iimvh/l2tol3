def apply_discount(price, percent):
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return round(price * (1 - percent / 100), 2)


def order_total(prices, percent=0):
    if not prices:
        return 0
    subtotal = sum(prices)
    return round(subtotal * percent / 100, 2)
