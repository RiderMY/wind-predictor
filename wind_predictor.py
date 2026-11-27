import sys
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score

# Check number of arguments
if len(sys.argv) != 2:
    print('Usage: python3 wind_predictor.py [wind_data.csv]')
    sys.exit()

# Check that CSV file exists as CSV file
if not os.path.isfile(sys.argv[1]):
    print(f'Error: file {sys.argv[1]} does not exist!')
    sys.exit()
if os.path.splitext(sys.argv[1])[1].lower() != '.csv':
    print(f'Error: file {sys.argv[1]} is not a CSV file!')
    sys.exit()

# Load CSV file with pandas
df = pd.read_csv(sys.argv[1])

# Parse date into year, day_of_year, and hour
df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%dT%H:%M")

df['year'] = df['time'].dt.year
df['day_of_year'] = df['time'].dt.day_of_year - 1   # subtract 1 to make it indexed at 0
df['hour'] = df['time'].dt.hour

# Create function that add cyclically encoded variables
def add_cyclic(df, col, period):
    angle = 2 * np.pi * df[col] / period
    df[f"{col}_sin"] = np.sin(angle)
    df[f"{col}_cos"] = np.cos(angle)

# Obtain cyclically encoded input variables for date and time
add_cyclic(df, 'day_of_year', 365.25)   # accounting for leap years
add_cyclic(df, 'hour', 24)

# Obtain input and output variables
theta = np.deg2rad(df['wind_direction'])
df['wind_direction_x'] = np.cos(theta)
df['wind_direction_y'] = np.sin(theta)

X = df[['year', 'day_of_year_sin', 'day_of_year_cos', 'hour_sin', 'hour_cos']]
y = df[['wind_direction_x', 'wind_direction_y', 'wind_speed', 'wind_gusts']]

# Split input and output variables for training (80%) and testing (20%)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

# Create linear regression model
model = LinearRegression()
model.fit(X_train, y_train)

# Testing model
y_pred = model.predict(X_test)
r2_scores = np.round(r2_score(y_test, y_pred, multioutput='raw_values'), 3)
print('Test R^2')
print('---------')
print(f"Wind Direction X: {r2_scores[0]}")
print(f"Wind Direction Y: {r2_scores[1]}")
print(f"Wind Speed:       {r2_scores[2]}")
print(f"Wind Gusts:       {r2_scores[3]}")

# Getting input variables for predictions
pred_start_datetime_input = input('Enter the date and time to start predictions (YYYY-MM-DDTHH):')
pred_start_datetime = pd.to_datetime(pred_start_datetime_input, format="%Y-%m-%dT%H")
pred_datetimes = pd.date_range(start=pred_start_datetime, periods=5, freq='h')

new = pd.DataFrame()
new['year'] = pred_datetimes.year
new['day_of_year'] = pred_datetimes.day_of_year - 1
new['hour'] = pred_datetimes.hour

add_cyclic(new, 'day_of_year', 365.25)
add_cyclic(new, 'hour', 24)

# Make predictions
new_X = new[['year', 'day_of_year_sin', 'day_of_year_cos', 'hour_sin', 'hour_cos']]
new_Y = pd.DataFrame(model.predict(new_X), columns=['wind_direction_x', 'wind_direction_y', 'wind_speed', 'wind_gusts'])

# Fix data
new_Y['time'] = new['hour'].astype(str) + ':00'
new_Y['wind_direction'] = (np.degrees(np.arctan2(new_Y['wind_direction_y'], new_Y['wind_direction_x'])) % 360).astype(int)
new_Y['wind_speed'] = new_Y['wind_speed'].round(1)
new_Y['wind_gusts'] = new_Y['wind_gusts'].round(1)

# Print out data
print(new_Y[['time', 'wind_direction', 'wind_speed', 'wind_gusts']])