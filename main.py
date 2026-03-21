import logging
from converters import *


def main():
    user_currency_from = (input('Введите значение валюты из которой переводим: \n')).upper()
    user_currency_to = (input('Введите значение валюты в которую переводим: \n')).upper()
    amount = int(input(f'Введите значение в {user_currency_from}: \n'))

    converter = CurrencyConverter(user_currency_from, user_currency_to)
    logging.info(f"{amount} {user_currency_from} to {user_currency_to}: {converter.convert_currency(amount)}")


if __name__ == "__main__":
    main()