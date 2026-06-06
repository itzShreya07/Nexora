from app.simulator.customer_generator import generate_customers
from app.simulator.account_generator import generate_accounts
from app.simulator.merchant_generator import generate_merchants
from app.simulator.device_generator import generate_devices
from app.simulator.transaction_generator import generate_transactions

customers = generate_customers(5)

accounts = generate_accounts(
    customers,
    accounts_per_customer=2
)

merchants = generate_merchants(5)

devices = generate_devices(customers)

transactions = generate_transactions(
    accounts=accounts,
    merchants=merchants,
    devices=devices,
    count=10
)

print("\nCustomer:")
print(customers[0])

print("\nAccount:")
print(accounts[0])

print("\nMerchant:")
print(merchants[0])

print("\nDevice:")
print(devices[0])

print("\nTransaction:")
print(transactions[0])