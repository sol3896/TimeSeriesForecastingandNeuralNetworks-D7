# Lab Submission Instructions

---

## Student Details

**Name of the team on GitHub Classroom:** d7

**Team Member Contributions:**

**Member 1**

| **Details**                                                                                        | **Comment** |
|:---------------------------------------------------------------------------------------------------|:------------|
| **Student ID:**                                                                                    | 170186      |
| **Name:**                                                                                          | Hassan Kulubya |
| **What part of the lab did you personally contribute to,** <br>**and what did you learn from it?** | Notebooks 1 and 2 for the group stock, Microsoft (MSFT). I chose and justified MSFT (a long, clean Yahoo Finance history that is not NVDA, and a natural fit with the S&P 500 and XLK predictors), set `TARGET_TICKER` in `tslab/config.py`, and downloaded the snapshot with `python download_data.py --target MSFT` on 3 December 2026 (Africa/Nairobi). The quality report showed 2,981 trading days from 2015-01-02 to 2026-11-09, with no duplicate dates, missing values, non-positive prices, zero-volume days, or high-below-low records; the longest gap was 4 days, and six days moved by more than 10 percent (none of these were deleted). I ran the notebooks end to end, saved the last-90-day candlestick chart, and recorded the ADF and KPSS results. I learned that MSFT closing prices are non-stationary (ADF p-value 0.9685, KPSS p-value 0.01 or smaller) while the log returns are stationary (ADF p-value 0.0000, KPSS p-value 0.10 or larger), which is why the later notebooks should forecast the next-day log return and convert it back to a price rather than forecasting the price level directly. |

**Member 2**

| **Details**                                                                                        | **Comment** |
|:---------------------------------------------------------------------------------------------------|:------------|
| **Student ID:**                                                                                    | 166910 |
| **Name:**                                                                                          | Sol Ikamar |
| **What part of the lab did you personally contribute to,** <br>**and what did you learn from it?** | Notebook 3 (classical forecasting baselines) for MSFT. I set up the group's GitHub fork and branches, and built and evaluated the naive, drift, 20-day moving average, simple exponential smoothing, ARIMA (order chosen by AIC on the first training block only), ARMA and ARMAX (seven predictors, shifted by one day) forecasts with walk-forward validation over 1,781 test days, comparing each one with the naive forecast using the Diebold-Mariano test. I also answered the seven exercises, including the look-ahead experiment and a SARIMA model with a weekly pattern. I learned that a forecast can look perfect on a price chart and still be no better than "tomorrow equals today": for MSFT the naive forecast had the lowest RMSE (USD 5.78), no classical model was significantly better, and the 20-day moving average was significantly worse. Removing the one-day shift on the predictors raised the out-of-sample R² from 0.011 to 0.607, which taught me how look-ahead bias can make a useless model look excellent. I also learned that the 63-day forecast is honest only with its interval, which for MSFT runs from about USD 426 to USD 691. |

**Member 3**

| **Details**                                                                                        | **Comment** |
|:---------------------------------------------------------------------------------------------------|:------------|
| **Student ID:**                                                                                    | 158393 |
| **Name:**                                                                                          | Dilcon Kihoro |
| **What part of the lab did you personally contribute to,** <br>**and what did you learn from it?** | Notebook 4 (forecasting with many predictors). I built the feature set of returns, volatility, technical indicators, volume, calendar and other-market predictors, and ran the look-ahead (truncation) test on every feature; it also caught the deliberately centred rolling window. I tuned Ridge regression and gradient boosting only on labels resolved before the first test date, evaluated both with walk-forward validation and the Diebold-Mariano test against the naive forecast, ran the feature-group ablation, estimated a 10% to 90% prediction range with quantile gradient boosting and measured its coverage, and ran the long/short back-test at 0, 5 and 10 basis points against buy and hold. I learned that adding many predictors does not by itself beat the naive forecast, that a small R² difference in an ablation is not a finding, that the coverage of an interval has to be checked against its nominal level to see whether a model is overconfident, and that transaction costs quickly erase a weak directional edge. |

**Member 4**

| **Details**                                                                                        | **Comment** |
|:---------------------------------------------------------------------------------------------------|:------------|
| **Student ID:**                                                                                    | 168873 |
| **Name:**                                                                                          | Shantelle Nkatha |
| **What part of the lab did you personally contribute to,** <br>**and what did you learn from it?** | Notebooks 5 and 6 (neural networks) for MSFT. In Notebook 5 I completed the exercises on hidden units, learning rates, sample size, L2 regularisation and the LSTM forget gate. In Notebook 6 I trained MLP, LSTM, GRU, 1D CNN and Transformer networks on 20-day windows of 20 features, with the scaler fitted on the training block only, the last 15% of each training block used for early stopping, and seeds 42, 43 and 44 averaged into an ensemble. I tuned a GRU over the window length (10 or 20 days), the number of units (8 or 32) and the dropout rate (0.1 or 0.4) on the first validation block only, reported the zero-forecast baseline loss next to the validation loss, measured the spread across seeds, checked for a GPU, and ran the tuned GRU through the back-test with costs. I learned that a network trained on raw prices looks good on a chart but failed badly (RMSE USD 53.55 against USD 7.63 for the naive forecast on the same test period), and that on returns the best network, the CNN (USD 5.80), still did not beat the naive forecast (USD 5.78), while the Transformer was significantly worse (p = 0.0024). I also learned that the differences between seeds can be as large as the differences between architectures, so a single run proves nothing. |

**Member 5**

| **Details**                                                                                        | **Comment** |
|:---------------------------------------------------------------------------------------------------|:------------|
| **Student ID:**                                                                                    | 151109 |
| **Name:**                                                                                          | Emmanuel Ogaro |
| **What part of the lab did you personally contribute to,** <br>**and what did you learn from it?** | I worked on Notebook 7, evaluated the MSFT forecasts at 1, 5, 21, and 63 trading sessions, prepared the forecast CSVs and Power BI report, and put together the video demonstration. I learned to check how often a forecast interval actually contains the closing price. Our 63-session interval was wider than our next-day interval, yet its observed coverage was lower. |

## Scenario

Your client is a portfolio manager at a financial institution. The manager wants to know what the **closing price of one stock** is likely to do over the next trading day, the next week, the next month and the next quarter (63 business days). The manager has been disappointed before by forecasts that looked excellent on a chart and failed in practice, so the client has set one condition:

> Show me that your forecast beats the simplest possible forecast ("tomorrow will be the same as today") on days that your model never saw, and tell me honestly how uncertain it is.

You will answer that question using **real market data** and **several predictors at once**, with the methods taught in the notebooks.

---

## Dataset

1. Your group must forecast **a stock that is different from NVDA**. Choose a company whose price history is available on Yahoo Finance (for example MSFT, JPM, TSLA, NVDA, KO, or a company listed on another exchange).
2. Download the data with the helper script:

    ```shell
    python download_data.py --target MSFT
    ```

    and then set `TARGET_TICKER = "MSFT"` in `tslab/config.py`, so that the notebooks load your stock.
3. If your stock is not available on Yahoo Finance (many Nairobi Securities Exchange shares are not), download the daily prices by hand from another site and let the script clean the file:

    ```shell
    python download_data.py --target SCOM --from-csv "data/Download Data - STOCK_KE_XNAI_SCOM.csv"
    ```

    Check the quality report that the script prints. Missing days, repeated prices (no trading), and very short histories will limit what you can do, and you must say so in your report. A history shorter than about four years cannot support the walk-forward settings used in the notebooks; reduce `INITIAL_TRAIN` in `tslab/config.py` and explain your choice.
4. The predictors (S&P 500, a technology fund, VIX, 10-year yield, US dollar, Brent crude, gold) are downloaded for you. You may add or replace predictors if you can justify why they would matter for **your** stock (for example, a local index for a local stock). Predictors must be known **before** the day you forecast.
5. State the **date on which you downloaded your data**. Market data providers revise history, so the date matters.

---

## What Every Tier Must Respect

These rules apply to Baseline, Intermediate and Advanced alike. They are the reason this lab exists.

1. **Forecast the return, then convert to a price.** A one-day-ahead prediction of the closing price is the last close multiplied by `exp(predicted log return)`.
2. **Never shuffle time.** Use walk-forward (expanding window) validation, as in Notebook 3. A random train/test split on a time series is a serious error.
3. **Fit every scaler and every model on the training block only.**
4. **Tune on data that is before your test period**, never on the test period.
5. **Compare every model with the naive forecast**, and report whether the difference is statistically significant (Diebold-Mariano test). A model that does not beat the naive forecast is a valid finding. You will not lose marks for an honest negative result. You will lose marks for hiding it.
6. **Run the look-ahead test** (`check_no_lookahead`) on every feature that you add.

---

## Baseline (Required)

1. **Prepare and understand your data**
   - Run the data quality report for your stock, and plot a candlestick chart for a period of your choice.
   - Test the closing price and the log return for stationarity (ADF and KPSS), and state the conclusion.

2. **Forecast with multiple predictors**
   - Build the forecast of the next-day log return using the feature set of Notebook 4 (or an improved one), with **at least one** model from this list: ARMAX, Ridge regression, gradient boosting.
   - Evaluate it with walk-forward validation, and report RMSE, MAE, the out-of-sample R2 and the directional accuracy **next to the naive forecast**.

3. **Produce the 63-day forecast**
   - Produce a forecast of the closing price for the next 63 business days, **with a lower and an upper bound**.
   - Save it as `./data/forecast_basic.csv` (columns: `date`, `forecast`, `lower`, `upper`).

4. **Power BI**
   - Import the CSV file and create a line chart that shows the last year of actual closing prices, the forecast, and the range.

5. **A short written verdict** (about half a page, in this file or in a separate file) that a portfolio manager could understand: does your model beat the naive forecast, how do you know, and how much should the client trust the 63-day forecast?

---

## Intermediate Level (Recommended)

Everything in Baseline, and:

1. **Compare at least three forecasts**
   - The naive forecast, one classical model (ARIMA, ARMAX or exponential smoothing), and one machine learning model (Ridge or gradient boosting) with many predictors.
   - Use the Diebold-Mariano test for each model against the naive forecast.

2. **Feature ablation**
   - Run a feature group ablation (Notebook 4, Step 8) and explain, in your own words, which group of predictors helps and which does not. Remember that a very small R2 difference is not a finding.

3. **Prediction intervals**
   - Estimate a 10% to 90% range with quantile regression, and report the **coverage** (the share of actual outcomes inside the range). Comment on whether the model is overconfident.

4. **Multi-horizon results**
   - Report the skill of your model at horizons of 1, 5, 21 and 63 days (Notebook 7), and explain why it changes with the horizon.

5. **Save and visualise**
   - Save all the forecasts in one CSV file, with a separate column for each method (`./data/forecast_intermediate.csv`).
   - Create a Power BI dashboard with a line chart comparing the methods, a table of the forecast values, and a card or table that shows the error metrics of each method.

---

## Advanced Level (Optional)

Everything in Intermediate, and:

1. **A neural network**
   - Train at least one recurrent or convolutional network (LSTM, GRU or CNN) on windows of your features, using the protocol of Notebook 6: scalers fitted on the training block only, a validation share taken from the **end** of the training block, early stopping, and a fixed random seed.
   - Report the **zero-forecast baseline** loss next to your validation loss, so that a reader can see whether the network learned anything.

2. **Tuning and stability**
   - Tune at least two hyperparameters (for example the window length, the number of units, or the dropout rate) using the validation data **only**, and show the results in a table.
   - Train with at least three different seeds and report the spread of the results. Explain what the spread tells you.

3. **Save and visualise**
   - Save all the forecasts, with a column for each model and each neural network configuration, in a single CSV file (`./data/forecast_advanced.csv`).
   - Create a Power BI dashboard with comparative charts for all the models, a summary table, and a visual that highlights differences between models (for example error metrics, or the cumulative back-test curves).

4. **A back-test with costs**
   - Run the long/short experiment of Notebook 4 (Step 11) for your best model, with transaction costs of 0, 5 and 10 basis points, and compare it with buy and hold. Explain why the result is not a trading recommendation.

5. **Use of an NVIDIA GPU (optional)**
   - If you have access to an NVIDIA GPU, explain what is needed to use it for training (see the note in Notebook 6), and document the effect on training time and on the results.

---

## MSFT forecast verdict

The no-change forecast had the lowest closing-price RMSE at all four horizons in Notebook 7. For the next trading session, its RMSE was USD 5.78 versus USD 5.89 for gradient boosting. The Diebold–Mariano test found that boosting had higher squared return loss than the benchmark at that horizon (p = 0.023). At 63 sessions the direct ARX model had a positive return R², but its Diebold–Mariano result gave little evidence of a sustained improvement (p = 0.537). I would use the last observed close of USD 544.13 as the benchmark for assessing the projected paths.

From the 9 November 2026 data cutoff, the gradient boosting estimate for business day 63 was USD 560.14, with a pointwise range of USD 469.75 to USD 614.69. The nominal 80% range covered about 77% of next-day closes and 53% at the 63-session horizon. The quarter-ahead range gives a sense of the size of plausible price moves, and its historical coverage calls for caution when using it to judge the chance of a specific closing price. The estimates describe this fixed snapshot and its forecast period.

## General Instructions

- Every CSV file must contain a date column for the forecast period.
- Use the notebooks and the `tslab` package as your guide. You may copy and adapt code from them. You must be able to **explain every line** that you submit.
- Use your own words in the written parts. Describe what **your** results show, not what the notebooks said about the NVDA data.
- Keep your results reproducible: set the random seed, state the download date of your data, and make sure the notebooks run from top to bottom after a restart of the kernel.

### Video Demonstration

For all three tiers, submit the link to a short video (not more than 4 minutes) that shows:

1. Your stock and the data quality report.
2. Your main result table, with the naive forecast in it, and what you conclude from it.
3. Your Power BI report or dashboard with the forecast and the range.

| **Key**                | **Value** |
|:-----------------------|:----------|
| **Link to the video:** | [D7 demo video](https://drive.google.com/file/d/1rheODp1S7qk8JBJdqwbKl-cF-2ijC3UE/view?usp=drive_link) |

---

## How Your Submission Will Be Marked (Out of 100)

| #   | What you need to show                                                                                                                | Marks |
|:----|:-------------------------------------------------------------------------------------------------------------------------------------|------:|
| 1   | **Data**: a justified stock, a data quality check, a stated download date, and a stationarity analysis                               | 10    |
| 2   | **Honest validation**: walk-forward validation, no look-ahead, tuning before the test period, scalers fitted on the training block   | 25    |
| 3   | **Evaluation against the naive forecast**: metrics, the Diebold-Mariano test, and a correct reading of the result                    | 20    |
| 4   | **Modelling quality** for your tier (see the tier descriptions above)                                                                | 15    |
| 5   | **Uncertainty**: a forecast range, and (Intermediate and Advanced) the coverage of the range                                          | 10    |
| 6   | **Power BI** report or dashboard for your tier, readable by a manager                                                                | 10    |
| 7   | **Written verdict and video**: clear, honest, in your own words, within 4 minutes                                                    | 10    |

### Caps (these apply to the whole submission)

- **No naive forecast as a comparison**: your total is capped at 50.
- **Randomly shuffled train/test split, or any scaler or model that was fitted using the test period**: your total is capped at 50.
- **Features that use future information** (look-ahead bias) in the final model: your total is capped at 60.
- **Same stock as the notebooks (NVDA)**: your total is capped at 60.
- **No individual contribution documented** for a team member: minus 5 for each such member.

### Grading Approach

- Baseline = Pass >= 60%
- Intermediate = Merit 75 to 85%
- Advanced = Distinction >= 86%

A model that does **not** beat the naive forecast does not lose marks for that reason. A claim that it does, without the evidence, does.

### Before You Submit, Check

- [ ] The notebooks run from top to bottom after restarting the kernel.
- [ ] The naive forecast appears in every result table.
- [ ] The CSV files for your tier are in the `data` folder and open correctly in Power BI.
- [ ] Your written verdict says plainly whether the model beats the naive forecast.
- [ ] The video is not longer than 4 minutes and the link works without a login.
- [ ] The contribution of every team member is filled in at the top of this file.
