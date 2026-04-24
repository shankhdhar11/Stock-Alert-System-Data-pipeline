import pandas as pd
import requests
import mysql.connector as sql
import os

api_key="NFSUXFPKMX3M3PEX"
symbol="JPM"

def fetch_api_data(symbol , api_key):
    url=f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={symbol}&apikey={api_key}"
    response=requests.get(url)
    if response.status_code == 200:
        print("Data fetched successfully")
        raw_data=response.json()
        return raw_data
    else:
        print(f"failed to fetch data. status_code={response.status_code}")
        return None
    
def process_data(raw_data):
    if raw_data is None:
        print("No data to process")
        return None
    else:
        time_series=raw_data["Time Series (Daily)"]
        data=pd.DataFrame.from_dict(time_series , orient="index")
        data.rename(columns={
            "1. open":"open" , 
            "2. high":"high" , 
            "3. low":"low" , 
            "4. close":"close" , 
            "5. volume":"volume"
        } , inplace=True)
        data.reset_index(inplace=True)
        data.rename(columns={"index":"date"} , inplace=True)


    #Now checking for the null values
    print("Now checking for missing values or null values......")
    if data.isnull().sum().any():
        print("Missing values are found. Filling missing values using forward fill")
        #filling the missing values using forward fill method
        data.fillna(method="ffill" , inplace=True)
    else:
        print("No missing values are found")

    #Now checking for the duplicate values
    print("NOW checking for duplicated values ......")
    if data.duplicated().any():
        print("Duplicate values are found. Removing duplcate values")
        #removing the duplicated values
        data.drop_duplicates(inplace=True)
    else:
        print("No duplicate values are found")

    #checking the format of date column
    print("Now checking the format of date column.....")
    try:
        data["date"]=pd.to_datetime(data["date"])
        print("Data column format is corrected successfully")
    except Exception as e:
        print(f"Error in converting date column to datetime format: {e}")
    
    # sorting data from old to new
    print("Now sorting the data from old to new.....")
    data.sort_values("date" , inplace=True)
    print("Data sorted successfully")

    #Datatype conversion
    print("Now converting the datatypes of columns to appropriate types.....")
    try:
        data[["open" , "high" , "low" , "close" , "volume"]]=data[["open" , "high" , "low" , "close" , "volume"]].astype(float)
        print("Data type conversion succesfull")
    except Exception as e:
        print(f"Error in converting datatypes: {e}")

    #removing outliers using IQR method
    print("Now removing outliers using IQR method.....")
    #Removing negative values 
    try:
        data=data[(data["open"]>0) &
                  (data["high"]>0) &
                  (data["low"]>0) &
                  (data["close"]>0) &
                  (data["volume"]>0)]
    except Exception as e:
        print(f"Error in removing negative values outliers: {e}")

    columns_list=["open" , "high" , "low" , "close" , "volume"]
    for column in columns_list:
        q1=data[column].quantile(0.25)
        q2=data[column].quantile(0.75)
        iqr=q2-q1
        lower_bound=q1-1.5*iqr
        upper_bound=q2+1.5*iqr
        data[column]=data[column].clip(lower_bound , upper_bound)
    print("outliers removed successfully")

    #feature engineering

    data["daily_returns"]=data["close"].pct_change()
    data["moving_average_7"]=data["close"].rolling(7).mean()
    data["moving_average_30"]=data["close"].rolling(30).mean()
    data["volatility"] = data["daily_returns"].rolling(7).std()
    data["hl_spread"] = data["high"] - data["low"]
    data.fillna(0, inplace=True)

    print("Data processed successfully")
    return data

def processed_data_loading(data):
    try:

        conn=sql.connect(
            host="localhost",
            user="root",
            password="12345",
            database="data_engineering_project"
        )

        cursor=conn.cursor()

        cursor.execute(""" 
            create table if not exists stocks_table(
                       date Date,
                       open float,
                       high float,
                       low float,
                       close float,
                       volume float,
                       daily_returns float,
                       moving_average_7 float,
                       moving_average_30 float,
                       volatility float,
                       hl_spread float)
""")
        
        insert_query = """
        INSERT INTO stocks_table (
            date, open, high, low, close, volume,
            daily_returns, moving_average_7,
            moving_average_30, volatility, hl_spread
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        # Convert dataframe to tuples
        for row in data.itertuples(index=False):
            cursor.execute(insert_query, (
                row.date,
                row.open,
                row.high,
                row.low,
                row.close,
                row.volume,
                row.daily_returns,
                row.moving_average_7,
                row.moving_average_30,
                row.volatility,
                row.hl_spread
            ))

        conn.commit()
        print("Data loaded successfully into MySQL")
    except Exception as e:
        print(f"Mysql error: {e}")

#creating a function to generate alerts based on certain conditions
def generate_alerts(data):
    alerts=[]
    row=data.iloc[-1]
    
    if row["open"]>300 and row["close"]>300:
        alerts.append(f"Alert: stock price was above 300 today: {row['close']}")
    elif row["open"]<200 and row["close"]<200:
        alerts.append(f"Alert: stock price was below 200 today: {row['close']}")
    elif row["open"]<200 and row["close"]>200 or row["close"]>300:
        alerts.append(f"Alert: stock price was volatile today , stock price was increased much than the opening price")
    elif row["open"]>300 and row["close"]<300 or row["close"]<200:
        alerts.append(f"Alert: stock price was volatile today  , stock price was decreased much than the opening price")
    elif row["daily_returns"]<-0.03:
        alerts.append("Alert: sharp price drop today, daily_returns is less than -0.03")
    elif row["daily_returns"]>0.03:
        alerts.append("Alert: sharp price increase today , daily_returns is greater than 0.03")
    elif row["volatility"]>0.03:
        alerts.append("Alert: high volatility today")
    elif row["moving_average_7"] > row["moving_average_30"]:
        alerts.append("📈 Bullish crossover")
    elif row["moving_average_7"] < row["moving_average_30"]:
        alerts.append("📈 Bearish crossover")
    return alerts

def final_result_loading(alert):
    try:
        conn=sql.connect(
            host="Localhost",
            user="root",
            password="12345",
            database="data_engineering_project"
        )

        cursor=conn.cursor()

        cursor.execute(
            "create table if not exists todays_market_trend_of_jpm(alert varchar(255))"
        )

        for alert in alerts:
            cursor.execute(
            "insert into todays_market_trend_of_jpm(alert) values(%s)", (alert,)
        )
        conn.commit()

    except Exception as e:
        print(f"Mysql error: {e}")
        

processed_data=process_data(fetch_api_data(symbol , api_key))
print(processed_data_loading(processed_data))

print("Alerts occured as per today's stock data:")
alerts=generate_alerts(processed_data)
for alert in alerts:
    print(alert)
final_result_loading(alerts)


    
