class Money:
    def __init__(self, amount: int | float, currency: str | None = None) -> None:
        self.amount = amount
        self.currency = currency