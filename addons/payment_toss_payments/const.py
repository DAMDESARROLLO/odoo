SUPPORTED_CURRENCIES = [
    'KRW',
]

# The codes of the payment methods to activate when Toss Payments is activated.
DEFAULT_PAYMENT_METHOD_CODES = {
    # Primary payment methods.
    'card',
    'bank_transfer',
    'virtual_account',
    'mobile_phone',
}

# Mapping of payment method codes to Toss Payments codes.
PAYMENT_METHODS_MAPPING = {
    "card": "CARD",
    "virtual_account": "VIRTUAL_ACCOUNT",
    "bank_transfer": "TRANSFER",
    "mobile_phone": "MOBILE_PHONE",
}
