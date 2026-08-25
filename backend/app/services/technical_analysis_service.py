import pandas as pd
import numpy as np

class TechnicalAnalysisService:
    @staticmethod
    def add_indicators(df: pd.DataFrame, spy_df: pd.DataFrame = None) -> pd.DataFrame:
        """
        Calculates stationary technical, momentum, trend, volatility, volume, and candlestick indicators
        on OHLCV data to prevent lookahead bias and ensure tree model generalizability.
        """
        df = df.copy()

        close = df["Close"].astype(float)
        high = df["High"].astype(float)
        low = df["Low"].astype(float)
        open_p = df["Open"].astype(float)
        volume = df["Volume"].astype(float)

        # 1. Multi-horizon Returns (Stationary)
        df["RETURN_1"] = close.pct_change(1)
        df["RETURN_2"] = close.pct_change(2)
        df["RETURN_3"] = close.pct_change(3)
        df["RETURN_5"] = close.pct_change(5)
        df["RETURN_10"] = close.pct_change(10)
        df["RETURN_20"] = close.pct_change(20)

        log_ret = np.log(close / close.shift(1).replace(0, 1e-9)).fillna(0.0)
        df["LOG_RETURN_1"] = log_ret

        # 2. Moving Averages Ratios & Distances (Stationary!)
        sma_10 = close.rolling(10, min_periods=1).mean()
        sma_20 = close.rolling(20, min_periods=1).mean()
        sma_50 = close.rolling(50, min_periods=1).mean()
        sma_200 = close.rolling(200, min_periods=1).mean()

        ema_12 = close.ewm(span=12, adjust=False).mean()
        ema_26 = close.ewm(span=26, adjust=False).mean()

        df["DIST_SMA_10"] = (close - sma_10) / (sma_10.replace(0, 1e-9))
        df["DIST_SMA_20"] = (close - sma_20) / (sma_20.replace(0, 1e-9))
        df["DIST_SMA_50"] = (close - sma_50) / (sma_50.replace(0, 1e-9))
        df["DIST_SMA_200"] = (close - sma_200) / (sma_200.replace(0, 1e-9))

        df["DIST_EMA_12"] = (close - ema_12) / (ema_12.replace(0, 1e-9))
        df["DIST_EMA_26"] = (close - ema_26) / (ema_26.replace(0, 1e-9))

        df["SMA_RATIO_20_50"] = (sma_20 - sma_50) / (sma_50.replace(0, 1e-9))
        df["EMA_RATIO_12_26"] = (ema_12 - ema_26) / (ema_26.replace(0, 1e-9))

        # Backward compatibility aliases for existing services
        df["sma_20"] = sma_20
        df["sma_50"] = sma_50
        df["ema_12"] = ema_12
        df["ema_26"] = ema_26

        # 3. MACD Normalized
        macd_raw = ema_12 - ema_26
        macd_sig = macd_raw.ewm(span=9, adjust=False).mean()
        macd_diff = macd_raw - macd_sig
        df["macd"] = macd_raw
        df["macd_signal"] = macd_sig
        df["macd_diff"] = macd_diff
        df["MACD_NORM"] = macd_raw / (close.replace(0, 1e-9))
        df["MACD_SIGNAL_NORM"] = macd_sig / (close.replace(0, 1e-9))
        df["MACD_HIST_NORM"] = macd_diff / (close.replace(0, 1e-9))

        # 4. RSI (14)
        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -1 * delta.clip(upper=0)
        avg_gain = gain.rolling(14, min_periods=1).mean()
        avg_loss = loss.rolling(14, min_periods=1).mean()
        rs = avg_gain / (avg_loss.replace(0, 1e-9))
        df["rsi"] = 100 - (100 / (1 + rs))
        df["RSI"] = df["rsi"].fillna(50.0)

        # 5. ROC & Oscillators
        df["ROC_5"] = ((close - close.shift(5)) / close.shift(5).replace(0, 1e-9)) * 100
        df["ROC_10"] = ((close - close.shift(10)) / close.shift(10).replace(0, 1e-9)) * 100

        low_14 = low.rolling(14, min_periods=1).min()
        high_14 = high.rolling(14, min_periods=1).max()
        df["STOCH_K"] = 100 * ((close - low_14) / (high_14 - low_14).replace(0, 1e-9))
        df["STOCH_D"] = df["STOCH_K"].rolling(3, min_periods=1).mean()

        tp = (high + low + close) / 3.0
        tp_sma = tp.rolling(20, min_periods=1).mean()
        mad = (tp - tp_sma).abs().rolling(20, min_periods=1).mean()
        df["CCI"] = (tp - tp_sma) / (0.015 * mad.replace(0, 1e-9))

        # 6. Volatility & Bollinger Bands
        std_20 = close.rolling(20, min_periods=1).std().fillna(0.0)
        bb_upper = sma_20 + (std_20 * 2)
        bb_lower = sma_20 - (std_20 * 2)
        df["bb_upper"] = bb_upper
        df["bb_lower"] = bb_lower
        df["bb_width"] = (bb_upper - bb_lower) / (sma_20.replace(0, 1e-9))
        df["BB_WIDTH"] = df["bb_width"]
        df["BB_POS"] = (close - bb_lower) / ((bb_upper - bb_lower).replace(0, 1e-9))

        # ATR & Relative ATR
        prev_close = close.shift(1).fillna(close)
        tr1 = high - low
        tr2 = (high - prev_close).abs()
        tr3 = (low - prev_close).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr_14 = tr.rolling(14, min_periods=1).mean()
        df["atr"] = atr_14
        df["ATR_REL"] = atr_14 / (close.replace(0, 1e-9))

        # Volatility
        df["volatility"] = log_ret.rolling(20, min_periods=1).std().fillna(0.0) * np.sqrt(252) * 100
        df["VOLATILITY_20"] = df["volatility"]
        df["VOLATILITY_RATIO"] = df["VOLATILITY_20"] / (df["VOLATILITY_20"].rolling(60, min_periods=1).mean().replace(0, 1e-9))

        # ADX 14
        up_move = high - high.shift(1)
        down_move = low.shift(1) - low
        pos_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
        neg_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)
        pos_di = 100 * (pd.Series(pos_dm, index=df.index).rolling(14, min_periods=1).mean() / atr_14.replace(0, 1e-9))
        neg_di = 100 * (pd.Series(neg_dm, index=df.index).rolling(14, min_periods=1).mean() / atr_14.replace(0, 1e-9))
        dx = 100 * (pos_di - neg_di).abs() / ((pos_di + neg_di).replace(0, 1e-9))
        df["adx"] = dx.rolling(14, min_periods=1).mean().fillna(20.0)
        df["ADX"] = df["adx"]

        # VWAP (Rolling 20-day VWAP to keep it stationary)
        cum_tp_vol = (tp * volume).rolling(20, min_periods=1).sum()
        cum_vol = volume.rolling(20, min_periods=1).sum().replace(0, 1)
        df["vwap"] = cum_tp_vol / cum_vol

        # Momentum
        df["momentum"] = ((close - close.shift(10)) / close.shift(10).replace(0, 1e-9)) * 100
        df["momentum"] = df["momentum"].fillna(0.0)

        # 7. Volume Indicators
        vol_sma_20 = volume.rolling(20, min_periods=1).mean()
        df["VOLUME_RATIO"] = volume / (vol_sma_20.replace(0, 1e-9))

        obv_direction = np.sign(close.diff().fillna(0))
        obv = (obv_direction * volume).cumsum()
        df["OBV_RETURN_5"] = obv.pct_change(5).fillna(0.0)

        raw_money_flow = tp * volume
        pos_flow = pd.Series(np.where(tp > tp.shift(1), raw_money_flow, 0.0), index=df.index).rolling(14, min_periods=1).sum()
        neg_flow = pd.Series(np.where(tp < tp.shift(1), raw_money_flow, 0.0), index=df.index).rolling(14, min_periods=1).sum()
        money_ratio = pos_flow / (neg_flow.replace(0, 1e-9))
        df["MFI"] = 100 - (100 / (1 + money_ratio))

        # 8. Price Action / Candle Features
        df["BODY_SIZE"] = (close - open_p).abs() / (close.replace(0, 1e-9))
        df["UPPER_SHADOW"] = (high - np.maximum(close, open_p)) / (close.replace(0, 1e-9))
        df["LOWER_SHADOW"] = (np.minimum(close, open_p) - low) / (close.replace(0, 1e-9))
        df["PRICE_RANGE"] = (high - low) / (close.replace(0, 1e-9))

        # 9. Market Context Features (SPY)
        if spy_df is not None and not spy_df.empty:
            spy_close = spy_df.set_index("Date")["Close"].astype(float) if "Date" in spy_df.columns else spy_df["Close"].astype(float)
            df_idx = df["Date"] if "Date" in df.columns else df.index
            spy_ret_1 = spy_close.pct_change(1).reindex(df_idx).fillna(0.0).values
            spy_ret_5 = spy_close.pct_change(5).reindex(df_idx).fillna(0.0).values
            spy_vol_20 = (np.log(spy_close / spy_close.shift(1).replace(0, 1e-9)).rolling(20).std() * np.sqrt(252) * 100).reindex(df_idx).fillna(15.0).values

            df["SPY_RETURN_1"] = spy_ret_1
            df["SPY_RETURN_5"] = spy_ret_5
            df["SPY_VOLATILITY_20"] = spy_vol_20
            df["REL_PERF_SPY_5"] = df["RETURN_5"] - spy_ret_5
        else:
            df["SPY_RETURN_1"] = 0.0
            df["SPY_RETURN_5"] = 0.0
            df["SPY_VOLATILITY_20"] = 15.0
            df["REL_PERF_SPY_5"] = df["RETURN_5"]

        # Clean NaNs and infs
        df.replace([np.inf, -np.inf], np.nan, inplace=True)
        df.ffill(inplace=True)
        df.bfill(inplace=True)
        df.fillna(0.0, inplace=True)

        return df

