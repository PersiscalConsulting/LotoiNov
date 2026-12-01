def migrate(cr, version):
    # Orders that already had a manual rate only have it in currency_rate.
    cr.execute("""
        UPDATE purchase_order
           SET lotoi_manual_rate = currency_rate
         WHERE lotoi_manual_currency_rate
           AND lotoi_manual_rate_currency_id = currency_id
           AND currency_rate > 0
    """)
