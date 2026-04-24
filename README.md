# Stock-Alert-System-Data-pipeline
End-to-end Stock Market Data Engineering pipeline that fetches real-time data from Alpha Vantage API, processes and cleans it, engineers financial features like returns and volatility, stores it in MySQL, and generates rule-based trading alerts for market insights and decision-making.

📊 Stock Market Data Engineering & Alert Pipeline
🚀 Overview

This project is an end-to-end Stock Market Data Engineering Pipeline that fetches real-time stock data, processes it, engineers financial features, stores it in a database, and generates intelligent trading alerts based on market conditions.

It is designed to simulate a real-world data pipeline system used in fintech applications.

⚙️ Features
📡 Real-time stock data ingestion using Alpha Vantage API
🧹 Data cleaning (missing values, duplicates, type correction)
📊 Feature engineering (returns, volatility, moving averages, spread)
📉 Outlier detection using IQR method
🗄️ MySQL database integration for structured storage
🚨 Rule-based trading alert system
📈 Bullish / Bearish crossover detection

🧠 Tech Stack
1.Python 🐍
2.Pandas 📊
3.Requests 🌐
4.MySQL 🗄️
5.Alpha Vantage API 📡
🏗️ Pipeline Architecture
Data Source (Alpha Vantage API)
        ↓
Data Extraction (requests)
        ↓
Data Cleaning (Pandas)
        ↓
Feature Engineering
        ↓
Outlier Handling (IQR Method)
        ↓
MySQL Storage
        ↓
Alert Generation Engine
📊 Features Engineered
Daily Returns
Moving Average (7-day & 30-day)
Volatility (rolling std deviation)
High-Low Spread
OHLC-based transformations
🚨 Alert System Logic

The system generates alerts based on market behavior such as:

Sharp price increase or drop
High volatility detection
Bullish / Bearish moving average crossover
Price threshold conditions
🗄️ Database Schema

Table: stocks_table

Column	Description
date	Trading date
open	Opening price
high	Highest price
low	Lowest price
close	Closing price
volume	Trade volume
daily_returns	% change in price
moving_average_7	7-day MA
moving_average_30	30-day MA
volatility	Rolling volatility
hl_spread	High-Low difference 

Table:  todays_market_trend_of_jpm
alert: alerts as per the market trend
---Sample Output---
Data fetched successfully
Now checking for missing values or null values......
No missing values are found
NOW checking for duplicated values ......
No duplicate values are found
Now checking the format of date column.....
Data column format is corrected successfully
Now sorting the data from old to new.....
Data sorted successfully
Now converting the datatypes of columns to appropriate types.....
Data type conversion succesfull
Now removing outliers using IQR method.....
outliers removed successfully
Data processed successfully
Data loaded successfully into MySQL
None
Alerts occured as per today's stock data:
Alert: stock price was above 300 today: 311.69

Alerts occured as per today's stock data:
📈 Bullish crossover
Alert: high volatility today
Alert: sharp price increase today
🎯 Future Improvements
🔔 Telegram / Email alert integration
⏱️ Automated scheduler (cron / APScheduler)
📊 Streamlit dashboard for visualization
☁️ Cloud deployment (AWS / Render)
📦 Multi-stock portfolio tracking

Built by Devansh (ADS Tech Solutions)

