# The data folder

| File | What it is |
|:-----|:-----------|
| `target_MSFT.csv` | Daily Open, High, Low, Close and Volume of the stock our group forecasts (Microsoft). Prices are adjusted for splits and dividends. |
| `target_GOOGL.csv`, `target_NVDA.csv` | The original teaching snapshots for Alphabet and NVIDIA, left in the folder for reference. |
| `predictors.csv` | The daily closing level of the seven predictor markets: S&P 500 (`SP500`), a technology sector fund (`TECH`), the VIX (`VIX`), the 10-year US Treasury yield (`US10Y`), the US dollar index (`USD`), Brent crude oil (`BRENT`) and gold (`GOLD`). |
| `forecast_basic.csv` | Notebook 7's 63-business-day MSFT forecast and pointwise 10th–90th percentile bounds. |
| `forecast_intermediate.csv`, `forecast_advanced.csv` | Future closes by method. The Advanced export includes the direct neural forecasts. |
| `forecast_backtest.csv`, `forecast_skill.csv` | Historical next-day predictions by method and summary metrics at all four horizons. |
| `Download Data - STOCK_KE_XNAI_SCOM.csv` | A small example of a price file downloaded by hand (Safaricom, from MarketWatch). It shows what such a file looks like before it is cleaned. |

## Where the data comes from

The group's working snapshot was downloaded from Yahoo Finance with the `yfinance` Python package on **3 December 2026** (Africa/Nairobi, EAT), for the period **2 January 2015 to 9 November 2026**, using `python download_data.py --target MSFT`. That command wrote `target_MSFT.csv` and refreshed `predictors.csv`. The original teaching files `target_GOOGL.csv` and `target_NVDA.csv` are still in this folder.

The data is provided for teaching and for your own learning only. It remains subject to the terms of the data provider. Do not redistribute it, and do not use it for trading decisions.

## Why a fixed snapshot?

1. **Everyone gets the same numbers.** If your RMSE differs from a classmate's, you can look for a mistake in the code.
2. **Adjusted prices change over time.** Each time a company pays a dividend, the adjusted history is rewritten. Downloading on a different day can give slightly different numbers.
3. **A classroom of laptops should not all ask Yahoo Finance for the same data at the same moment.** Doing so can cause requests to be refused for the whole network.

## Using your own stock (for the submission)

```shell
python download_data.py --target MSFT
```

This downloads the new stock and the seven predictors, and replaces the two files above, so **copy this folder somewhere safe first** if you want to keep the originals. Then set `TARGET_TICKER = "MSFT"` in `tslab/config.py`.

If your stock is not available on Yahoo Finance (for example, many Nairobi Securities Exchange shares), download its daily prices by hand as a CSV file from another site, and let the script clean the file:

```shell
python download_data.py --target SCOM --from-csv "path/to/your/file.csv"
```

The file needs the columns Date, Open, High, Low, Close and Volume.
