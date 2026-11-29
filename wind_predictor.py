import os
import subprocess
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score

DATA_DIR = 'data'
os.makedirs(DATA_DIR, exist_ok=True)

# Get wind data file
wind_data_filename = input('Enter the historical wind data filename (.csv): ')

while (os.path.splitext(wind_data_filename)[1].lower() != '.csv'):
    print(f'ERROR: {wind_data_filename} is not a CSV file!')
    wind_data_filename = input('Enter the historical wind data file (.csv): ')

# Create or update wind data
def update_wind_data(wind_data_path):
    latitude = input('Latitude: ')
    longitude = input('Longitude: ')
    start_date = input('Start Date (YYYY-MM-DD): ')
    end_date = input('End Date (YYYY-MM-DD): ')
    result = subprocess.run(
        ['bash', './scraper.sh', latitude, longitude, start_date, end_date, wind_data_path],
        capture_output=True,
        text=True,
        check=True
    )
    print(result.stdout)

wind_data_path = os.path.join(DATA_DIR, os.path.basename(wind_data_filename))

if not os.path.isfile(wind_data_path):
    create_new = input(f'File {wind_data_filename} does not exist. Create a new one? (Y/n) ')
    if create_new.lower() != 'n':
        update_wind_data(wind_data_path)
    else:
        sys.exit()
else:
    update = input(f'Update {wind_data_filename}? (y/N) ')
    if update.lower() == 'y':
        update_wind_data(wind_data_path)
print()

# Load CSV file with pandas
print('Creating linear regression model...')
df = pd.read_csv(wind_data_path)

# Parse date into year, day_of_year, and hour
df['time'] = pd.to_datetime(df['time'], format='%Y-%m-%dT%H:%M')

df['year'] = df['time'].dt.year
df['day_of_year'] = df['time'].dt.day_of_year - 1   # subtract 1 to make it indexed at 0
df['hour'] = df['time'].dt.hour

# Create function that add cyclically encoded variables
def add_cyclic(df, col, period):
    angle = 2 * np.pi * df[col] / period
    df[f'{col}_sin'] = np.sin(angle)
    df[f'{col}_cos'] = np.cos(angle)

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
print('Testing model...')
y_pred = model.predict(X_test)
r2_scores = np.round(r2_score(y_test, y_pred, multioutput='raw_values'), 3)
print('Test Results (R^2):')
print(f'    Wind Direction X: {r2_scores[0]}')
print(f'    Wind Direction Y: {r2_scores[1]}')
print(f'    Wind Speed:       {r2_scores[2]}')
print(f'    Wind Gusts:       {r2_scores[3]}')
print()

# Getting input variables for predictions
pred_start_datetime_input = input('Enter the date and time to start predictions (YYYY-MM-DD HH): ')
pred_start_datetime = pd.to_datetime(pred_start_datetime_input, format='%Y-%m-%d %H')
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
new_Y['Time'] = pred_datetimes.strftime('%H:00')
new_Y['Wind dir. (°)'] = (np.degrees(np.arctan2(new_Y['wind_direction_y'], new_Y['wind_direction_x'])) % 360).astype(int)
new_Y['Wind (kt)'] = new_Y['wind_speed'].round(1)
new_Y['Wind gusts (kt)'] = new_Y['wind_gusts'].round(1)

# Print out data
print(new_Y[['Time', 'Wind dir. (°)', 'Wind (kt)', 'Wind gusts (kt)']].to_string(index=False))