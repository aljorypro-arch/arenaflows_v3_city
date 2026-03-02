import pandas as pd

def build_features(df):
    df = df.copy()

    # ATR
    df["ATR"] = (df["high"] - df["low"]).rolling(14).mean()

    # ATR mean
    df["ATR_mean"] = df["ATR"].rolling(30).mean()

    # Volume mean
    df["VOL_mean"] = df["volume"].rolling(30).mean()

    # MACD STD
    df["HIST_std"] = df["histogram"].rolling(20).std()

    return df