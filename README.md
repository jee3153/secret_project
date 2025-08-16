# transit_billing_system

A simple Python CLI application to **calculate transit fees for users' journeys**, similar to London's TfL system. Each journey's fare is calculated based on station zones, with rules for missing pairs (£5 fee), and daily/monthly price caps. Results are written to a CSV file.

## Features

- Calculates total fare for each user based on journeys and station zones
- Charges £5 for journeys with missing IN/OUT pairs
- Daily and monthly fee capping
- Outputs results as a CSV file for further use or analysis

## Usage

### **Run the CLI app**

```sh
python src/main.py <zones_file_path_from_data_dir> <journey_data_path_from_data_dir> <output_file_path_from_data_dir>
```
Example:

```sh
python src/main.py zone_map.csv journey_data.csv example_output.csv
```
- <zones_file_path>: Path to the CSV file containing zone information for stations
- <journey_data_path>: Path to the CSV file containing user journey data
- <output_file_path>: Path where you want the output CSV to be written

## **File Formats**
### **Zone Map (CSV)**
|station|zone|
|-------|----|
|oxford_circus|1|
|eailing|3|
|elephant_and_castle|2|
|richmond|4|

### **Journey Data (CSV)**
|user_id|station|direction|time|
|-------|-------|---------|----|
|user1|oxford_circus|IN|2025-04-04T09:40:00|
|user1|eailing|OUT|2025-04-04T10:00:00|
|user2|elephant_and_castle|IN|2025-04-04T12:10:00|


### **Output (CSV)**
|user|total_fee|
|----|------|
|user1|7.20|
|user2|5.00|

## Setup
It is recommended to use a virtual environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Note: If no requirements.txt is included, install Python 3.7+.

## Development
- **Format code with Black:**
```sh
black .
```
- **Run tests with pytest:**

```sh
pytest
```
### License
This project is for educational purposes. No license specified.

### Notes
- Handles missing journey pairs and enforces capping logic
- For further details, see the code in src/ and tests/ directories.

