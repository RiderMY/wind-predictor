# wind-predictor

This program grabs historical wind data and to predict wind conditions for the next five hours.

## The Problem

In competitive sailing, sailors who know what the wind will do will have an advantage against those who enter the day naively. Additionally, knowledge of the wind can aid in preparation and safety on the water. The difficulty in predicting the wind is that weather is often erratic, and inaccurate predictions can cost sailors injury and broken equipment. However, with regression technology, this type of prediction becomes possible.

## How It Works

The entry point file is `wind_predictor.py`. The program lets the user choose, create, or update the file that contains the historical wind data. If the file should be created or updated, the programs runs `scraper.sh` to grab data from Open-Meteo API. Then, the data is stored in a `pandas` `Dataframe`, input variables such as the day of year or the hour are cyclically encoded, and the data is used to fit a linear regression model with an 80/20 train-test split. Finally, after the user inputs a date and time to start predictions, predictions for the next five hours are given. An architecture diagram for this project is shown below.

![Project architecture diagram](./wind-predictor-architecture-diagram.png)

## Tech Stack

This project currently only supports Linux systems due to the codebase being made up of Bash and Python. In Bash, `jq` is used to parse the JSON data obtained from Open-Meteo. `numpy`, `pandas`, and `scikit-learn` are used to store and manipulate data and create the linear regression model. Open-Meteo API is used to grab historical wind data to fit the linear regression model.

## Setup Instructions

**This project currently only supports Linux.** In the terminal, run `git clone https://github.com/RiderMY/wind-predictor.git` to clone the repository. Then, set up a Python virtual environment using `python -m venv .venv`, and then enter the virtual environment using `source .venv/bin/activate`. If `jq` is not installed, run `sudo apt install jq` and verify installation with `jq --version`. In the virtual environment, run `pip install numpy pandas scikit-learn` to install the necessary Python libraries. With all dependencies installed, the program can be ran.

To run the program, enter the virtual environment, be in the `wind-predictor` directory, and run `python3 wind_predictor.py`. By default, there are two wind data files: `wind_data.csv` and `glade_springs_wind_data.csv`. `wind_data.csv` is a three-year span of historical data from West Lafayette, IN, and `glade_springs_wind_data.csv` is a five-year span of historical data from Glade Springs in Daniels, WV. An example run of this code may look like this:

```terminal
$ python3 wind_predictor.py
Enter the historical wind data filename (.csv): glade_springs_wind_data.csv
Update glade_springs_wind_data.csv? (y/N) n

Creating linear regression model...
Testing model...
Test Results (R^2):
    Wind Direction X: 0.037
    Wind Direction Y: 0.019
    Wind Speed:       0.148
    Wind Gusts:       0.188

Enter the date and time to start predictions (YYYY-MM-DD HH): 2026-11-27 14

 Time  Wind dir. (°)  Wind (kt)  Wind gusts (kt)
14:00            273        8.5             19.8
15:00            274        8.4             19.5
16:00            272        8.4             19.1
18:00            269        8.3             18.5
17:00            264        8.2             17.9
```

To grab wind data from an alternate location, a new CSV file must be created using the coordinates of that location. For instance, to make predictions for Chicago, IL from January 1 2021 to January 1, 2026, the user will run

```terminal
$ python3 wind_predictor.py
Enter the historical wind data filename (.csv): chicago_wind_data.csv
File chicago_wind_data.csv does not exist. Create a new one? (Y/n) y
Latitude: 41.8818
Longitude: -87.6232
Start Date (YYYY-MM-DD): 2021-01-01
End Date (YYYY-MM-DD): 2026-01-01
```

If the data is successfully acquired from Open-Meteo API, the message `Wind data successfullly retrieved.` is outputted. On the other hand, if the data is not successfully acquired, the message `Wind data retrieval failed!` is outputted and the program abruptly crashes. To update the historical wind data file, the process is similar to creating a new file: the user must input the cooridnates, start date, and end date.

## Roadmap

The initial roadmap for this project was structure as so:

- [x] Implement scraper to grab wind data from Open-Meteo API and store it in CSV file
- [x] Input and store historical wind data in Python with `pandas`
- [x] Implement linear regression model to predict wind behavior
- [x] Test model for accuracy

As the project developed, the roadmap also included:

- [x] Add ability to create and update historical wind data files
- [x] Organize historical wind data files in specialized `data` directory

In the future, I plan to:

- [ ] Add error and bad-input handling for all parts of `wind_predictor.py`
- [ ] Implement alternate regression models such as Random Forest Regression
- [ ] Implement interactive GUI for choosing cooridnate location
- [ ] Compare predictions to common forecasts such as ECMWF and HRRR

## Demo

A video demo of this program can be found [here](https://youtu.be/60hYZGQrAjU).
