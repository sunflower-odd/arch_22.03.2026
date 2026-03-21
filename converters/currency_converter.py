import os
import requests, json, logging, time

from dataclasses import dataclass

@dataclass
class ConverterConfig:
    timeout: int = 5
    max_retries: int = 3
    retry_delay: int = 2
    cache_expiry: int = 3600
    base_url: str = "https://api.exchangerate-api.com/v4/latest"
    cache_file_prefix: str = "exchange_rates"

class CurrencyConverter:
    def __init__(self, currency_from, currency_to, session=None):
        self.currency_from = currency_from
        self.currency_to = currency_to
        self.config = ConverterConfig()
        self.session = session or requests.Session()
        self._rates = None

    @property
    def url(self):
        return f"{self.config.base_url}/{self.currency_from}"

    @property
    def cache_file(self):
        return f"{self.config.cache_file_prefix}_{self.currency_from}_{self.currency_to}.json"

    @property
    def rates(self):
        if self._rates is None:
            self._rates = self.get_rates()
        return self._rates

    def _load_from_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    data = json.load(f)
                    if time.time() - data['timestamp'] < self.config.cache_expiry:
                        return data['rates']
            except (json.JSONDecodeError, KeyError):
                logging.warning("Invalid cache file. Fetching from API.")
                return None
        return None

    def _save_to_cache(self, rates):
        try:
            data = {'timestamp': time.time(), 'rates': rates}
            with open(self.cache_file, 'w') as f:
                json.dump(data, f)
        except IOError as e:
            logging.warning(f"Error saving to cache: {e}")

    def get_rates(self):
        rates = self._load_from_cache()
        if rates:
            return rates

        for attempt in range(self.config.max_retries):
            try:
                response = self.session.get(self.url, timeout=self.config.timeout)
                response.raise_for_status()
                data = response.json()
                rates = data['rates']
                self._save_to_cache(rates)
                return rates


            except requests.exceptions.RequestException as e:
                status_code = e.response.status_code if e.response else "N/A"
                reason = e.response.text if e.response else str(e)
                logging.error(f"HTTP error {status_code}: {reason} (attempt {attempt + 1}/{self.config.max_retries})")
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay)
                else:
                    logging.error("Max retries reached.  Unable to fetch rates.")
                    return None

            except (json.JSONDecodeError, KeyError) as e:
                logging.warning(f"Error processing JSON response: {e}")
                return None

    def convert_currency(self, amount):
        return amount * self.rates[self.currency_to]