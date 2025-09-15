import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils.dataframe import dataframe_to_rows
import io

# Fetch data
ticker = 'AAPL'
data = yf.download(ticker, period='6mo', interval='1d')
data['Close'] = data['Adj Close']

# MACD
ema12 = data['Close'].ewm(span=12, adjust=False).mean()
ema26 = data['Close'].ewm(span=26, adjust=False).mean()
data['MACD'] = ema12 - ema26
data['Signal'] = data['MACD'].ewm(span=9, adjust=False).mean()

# RSI
delta = data['Close'].diff()
gain = np.where(delta > 0, delta, 0)
loss = np.where(delta < 0, -delta, 0)
avg_gain = pd.Series(gain).rolling(window=14).mean()
avg_loss = pd.Series(loss).rolling(window=14).mean()
rs = avg_gain / avg_loss
data['RSI'] = 100 - (100 / (1 + rs))

# Bollinger Bands
ma20 = data['Close'].rolling(window=20).mean()
std20 = data['Close'].rolling(window=20).std()
data['Upper'] = ma20 + 2 * std20
data['Lower'] = ma20 - 2 * std20

# Plotting
fig, axs = plt.subplots(3, 1, figsize=(10, 12))
axs[0].plot(data['Close'], label='Close')
axs[0].plot(ma20, label='MA20')
axs[0].fill_between(data.index, data['Upper'], data['Lower'], color='gray', alpha=0.3)
axs[0].set_title('Bollinger Bands')
axs[0].legend()

axs[1].plot(data['MACD'], label='MACD')
axs[1].plot(data['Signal'], label='Signal')
axs[1].set_title('MACD')
axs[1].legend()

axs[2].plot(data['RSI'], label='RSI')
axs[2].axhline(70, color='red', linestyle='--')
axs[2].axhline(30, color='green', linestyle='--')
axs[2].set_title('RSI')
axs[2].legend()

plt.tight_layout()

# Save plot to memory
buf = io.BytesIO()
plt.savefig(buf, format='png')
buf.seek(0)

# Excel export
wb = Workbook()
ws = wb.active
ws.title = "AAPL Analysis"

# Insert data
for r in dataframe_to_rows(data[['Close', 'MACD', 'Signal', 'RSI', 'Upper', 'Lower']].dropna(), index=True, header=True):
    ws.append(r)

# Insert image
img = XLImage(buf)
ws.add_image(img, "H2")

# Save file
wb.save("AAPL_TA_Report.xlsx")
