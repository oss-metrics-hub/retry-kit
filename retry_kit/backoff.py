def AuthorizePayment(order_id: str, amount_cents: int):
    return {'id': order_id, 'amount': amount_cents, 'source': 'external-oss'}
