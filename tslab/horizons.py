"""Direct multi-horizon forecasts and Power BI exports for Notebook 7."""

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from tslab import config
from tslab.features import ALL_FEATURES, build_features, check_no_lookahead
from tslab.metrics import diebold_mariano, evaluate_forecast
from tslab.nnutils import BUILDERS, make_windows, set_seed
from tslab.validation import walk_forward_predict, walk_forward_splits


HORIZONS = (1, 5, 21, 63)
MAX_HORIZON = HORIZONS[-1]
CLASSICAL_FEATURES = ["ret_lag1", "SP500_ret_1d", "TECH_ret_1d", "VIX_change_1d",
                      "US10Y_change_5d", "USD_ret_1d", "BRENT_ret_1d", "GOLD_ret_1d"]


def forecast_features(frame):
    """Lag outside markets by one session because observation times differ."""
    market = frame.copy()
    predictors = list(config.PREDICTOR_TICKERS)
    market[predictors] = market[predictors].shift(1)
    return build_features(market)[ALL_FEATURES]


def boosting(loss="squared_error", quantile=None):
    return HistGradientBoostingRegressor(
        loss=loss, quantile=quantile, max_depth=2, learning_rate=0.03,
        max_iter=150, min_samples_leaf=40, l2_regularization=1.0,
        early_stopping=False, random_state=config.SEED,
    )


def forecast_inputs(frame):
    assert check_no_lookahead(frame, feature_function=forecast_features)
    features = forecast_features(frame).replace([np.inf, -np.inf], np.nan).dropna()
    close = frame["Close"]
    targets = pd.DataFrame({h: np.log(close.shift(-h) / close) for h in range(1, MAX_HORIZON + 1)})
    return features, targets.reindex(features.index)


def _folds(frame, index, horizon):
    # Work in full market-session positions, including any omitted feature rows.
    positions = frame.index.get_indexer(index)
    for train, test in walk_forward_splits(len(index), config.INITIAL_TRAIN, config.TEST_SIZE):
        resolved = train[positions[train] + horizon <= positions[test[0]]]
        yield resolved, test


def _methods(features):
    return {
        "direct_arx": (LinearRegression, features[CLASSICAL_FEATURES]),
        "ridge": (lambda: Ridge(alpha=100), features),
        "gradient_boosting": (boosting, features),
    }


def _bounds(low, high):
    return np.minimum(low, high), np.maximum(low, high)


@threadpool_limits.wrap(limits=2)
def evaluate_horizons(frame, features, targets):
    metrics, backtest = [], None
    for horizon in HORIZONS:
        actual_return = targets[horizon].dropna()
        inputs = features.loc[actual_return.index]
        folds = list(_folds(frame, inputs.index, horizon))
        predictions = {
            name: walk_forward_predict(factory, columns, actual_return, folds)
            for name, (factory, columns) in _methods(inputs).items()
        }
        low, high = _bounds(*[
            walk_forward_predict(lambda: boosting("quantile", quantile), inputs, actual_return, folds)
            for quantile in (0.10, 0.90)
        ])
        origins = pd.DataFrame(predictions).dropna().index
        actual = actual_return.loc[origins]
        current_close = frame.loc[origins, "Close"]
        realized_dates = frame.index[frame.index.get_indexer(origins) + horizon]
        realized_close = frame.loc[realized_dates, "Close"].to_numpy()
        naive = np.zeros(len(origins))
        for name, forecast in {"naive": naive, **predictions}.items():
            prediction = forecast if name == "naive" else forecast.loc[origins]
            row = evaluate_forecast(current_close, realized_close, prediction, name).to_dict()
            row["method"] = name
            if name != "naive":
                row["dm_statistic"], row["dm_p_value"] = diebold_mariano(actual, prediction, naive, horizon)
            row.update(horizon=horizon, test_rows=len(origins), date=realized_dates[-1],
                       first_test_date=realized_dates[0])
            if name == "gradient_boosting":
                lower, upper = low.loc[origins], high.loc[origins]
                row["interval_coverage"] = ((actual >= lower) & (actual <= upper)).mean()
                row["interval_width_pct"] = (np.exp(upper) - np.exp(lower)).mean() * 100
            metrics.append(row)
        if horizon == 1:
            backtest = pd.DataFrame({"date": realized_dates, "actual_close": realized_close,
                                     "naive_forecast": current_close.to_numpy()})
            for name, prediction in predictions.items():
                backtest[name] = (current_close * np.exp(prediction.loc[origins])).to_numpy()
            backtest["lower_10"] = (current_close * np.exp(low.loc[origins])).to_numpy()
            backtest["upper_90"] = (current_close * np.exp(high.loc[origins])).to_numpy()
    return pd.DataFrame(metrics), backtest


@threadpool_limits.wrap(limits=2)
def future_prices(frame, features, targets):
    last_close = frame["Close"].iloc[-1]
    last_date = frame.index[-1]
    assert features.index[-1] == last_date, "Latest session has missing forecast features."
    rows = []
    for horizon in range(1, MAX_HORIZON + 1):
        observed = targets[horizon].dropna()
        row = {"naive": last_close}
        for name, (factory, columns) in _methods(features).items():
            model = factory()
            if name == "ridge":
                model = make_pipeline(StandardScaler(), model)
            fitted = model.fit(columns.loc[observed.index], observed)
            predicted_return = fitted.predict(columns.iloc[[-1]])[0]
            row[name] = last_close * np.exp(predicted_return)
        low, high = _bounds(*[
            boosting("quantile", quantile).fit(features.loc[observed.index], observed).predict(features.iloc[[-1]])[0]
            for quantile in (0.10, 0.90)
        ])
        row.update(lower=last_close * np.exp(low), upper=last_close * np.exp(high))
        rows.append(row)
    dates = pd.bdate_range(last_date + pd.offsets.BDay(), periods=MAX_HORIZON, name="date")
    return pd.DataFrame(rows, index=dates)


def future_neural_prices(frame, features, targets, dates):
    """Refit Notebook 6 architectures to emit all 63 cumulative returns at once."""
    import keras

    observed = targets.dropna()
    positions = features.index.get_indexer(observed.index)
    validation = int(len(observed) * 0.85)
    validation_start = frame.index.get_loc(observed.index[validation])
    realized_63 = frame.index.get_indexer(observed.index) + MAX_HORIZON
    fit = realized_63 <= validation_start
    x_scaler = StandardScaler().fit(features.iloc[:positions[fit][-1] + 1])
    y_scaler = StandardScaler().fit(observed.loc[fit])
    x_scaled = x_scaler.transform(features)
    y_scaled = y_scaler.transform(observed)
    last_close = frame["Close"].iloc[-1]
    configurations = {name.lower(): (builder, 20, {}) for name, builder in BUILDERS.items()}
    configurations["tuned_gru"] = (BUILDERS["GRU"], 10, {"units": 32, "dropout": 0.4})
    price_paths = {}

    for name, (builder, window, settings) in configurations.items():
        windows, _ = make_windows(x_scaled, np.zeros(len(features)), window)
        usable_fit = fit & (positions >= window - 1)
        training = windows[positions[usable_fit] - window + 1]
        train_targets = y_scaled[usable_fit]
        validation_windows = windows[positions[validation:] - window + 1]
        seed_paths = []
        for seed in (config.SEED, config.SEED + 1, config.SEED + 2):
            keras.backend.clear_session()
            set_seed(seed)
            single_output = builder(window, features.shape[1], **settings)
            multi_output = keras.layers.Dense(MAX_HORIZON)(single_output.layers[-1].input)
            model = keras.Model(single_output.inputs[0], multi_output)
            model.compile(optimizer="adam", loss="mse")
            best_loss, best_weights, stale_epochs = np.inf, model.get_weights(), 0
            for _ in range(15):
                for start in range(0, len(training), 128):
                    model.train_on_batch(training[start:start + 128], train_targets[start:start + 128])
                error = np.asarray(model(validation_windows, training=False)) - y_scaled[validation:]
                loss = np.mean(error ** 2)
                if loss < best_loss:
                    best_loss, best_weights, stale_epochs = loss, model.get_weights(), 0
                else:
                    stale_epochs += 1
                    if stale_epochs == 4:
                        break
            model.set_weights(best_weights)
            scaled = np.asarray(model(windows[[-1]], training=False))
            seed_paths.append(y_scaler.inverse_transform(scaled)[0])
        price_paths[name] = last_close * np.exp(np.mean(seed_paths, axis=0))
        print(f"Exported {name}: three-seed average", flush=True)
    return pd.DataFrame(price_paths, index=dates)


def export_forecasts(path, metrics, backtest, neural_paths=None):
    basic = path[["gradient_boosting", "lower", "upper"]].rename(columns={"gradient_boosting": "forecast"})
    basic.to_csv(config.DATA_DIR / "forecast_basic.csv", float_format="%.6f")
    methods = path[["naive", "direct_arx", "ridge", "gradient_boosting"]]
    methods.to_csv(config.DATA_DIR / "forecast_intermediate.csv", float_format="%.6f")
    if neural_paths is not None:
        methods.join(neural_paths).to_csv(config.DATA_DIR / "forecast_advanced.csv", float_format="%.6f")
    backtest.to_csv(config.DATA_DIR / "forecast_backtest.csv", index=False, float_format="%.6f")
    metrics.to_csv(config.DATA_DIR / "forecast_skill.csv", index=False, float_format="%.8f")
