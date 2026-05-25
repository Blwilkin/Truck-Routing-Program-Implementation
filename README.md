# WGUPS Routing Program

A Python command-line routing simulation for the Western Governors University Parcel Service (WGUPS) delivery problem. The program loads package and distance data, assigns packages to three trucks, simulates delivery routes, tracks package status over time, and verifies that all delivery deadlines are met while keeping total mileage under 140 miles.

## Project Overview

This project implements a package delivery routing solution using:

- A custom hash table for package storage and lookup
- A lower-triangular distance table converted into a full distance map
- A three-truck delivery plan
- Delivery-time simulation based on truck speed and route distance
- Constraint handling for delayed packages, truck-specific packages, grouped packages, and corrected addresses
- A command-line interface for package status lookups and mileage reporting

The completed run produces a total mileage of **113.9 miles**, satisfying the requirement that total mileage remain below **140 miles**.

## Features

- Stores all package records in a custom-built hash table
- Looks up packages by package ID
- Displays package status at a user-provided time
- Displays all packages grouped by truck at a user-provided time
- Calculates per-truck mileage and total mileage
- Simulates package status changes over time:
  - At Hub
  - In Flight to Hub
  - En Route
  - Delivered
- Handles special package constraints:
  - Delayed packages unavailable until 9:05 AM
  - Package 9 address correction at 10:20 AM
  - Packages restricted to truck 2
  - Packages that must be delivered together
  - Deadline-sensitive deliveries

## Requirements

- Python 3.x
- No external Python libraries are required

The program uses only built-in Python functionality.

## File Structure

```text
.
├── wgups_routing.py   # Main routing simulation and CLI program
└── README.md          # Project documentation
```

> If your Python file has a different name, replace `wgups_routing.py` in the commands below with your actual filename.

## How to Run

From the project directory, run:

```bash
python wgups_routing.py
```

or, depending on your system:

```bash
python3 wgups_routing.py
```

When the program starts, it automatically:

1. Builds the distance map
2. Loads all package data into the hash table
3. Creates the three truck routes
4. Runs the route simulation
5. Validates that all packages are delivered
6. Validates that all deadline packages are delivered on time
7. Prints delivery snapshots
8. Opens the interactive CLI menu

## Program Menu

After the initial simulation, the program displays this menu:

```text
WGUPS Routing Program
1) Lookup package by ID at a time
2) View ALL packages by truck at a time
3) View total mileage (all trucks)
4) Exit
```

### Option 1: Lookup Package by ID

Prompts for:

- Package ID from 1 to 40
- Time in 24-hour `HH:MM` format

Example:

```text
Enter package ID (1-40): 15
Enter time (HH:MM 24-hr, e.g., 09:10): 08:45
```

The program prints the package address, deadline, weight, and status at that time.

### Option 2: View All Packages by Truck

Prompts for a time in 24-hour `HH:MM` format.

Example:

```text
Enter time (HH:MM 24-hr, e.g., 08:45): 10:00
```

The program prints a full truck-by-truck package status snapshot.

### Option 3: View Total Mileage

Prints each truck's route mileage and the combined mileage.

Expected mileage from the current route plan:

```text
Truck 1 miles: 34.0
Truck 2 miles: 46.5
Truck 3 miles: 33.4
TOTAL miles  : 113.9
```

### Option 4: Exit

Closes the program.

## Delivery Results

The current implementation completes with the following results:

| Truck | Finish Time | Miles |
|---|---:|---:|
| Truck 1 | 9:53 AM | 34.0 |
| Truck 2 | 11:38 AM | 46.5 |
| Truck 3 | 11:44 AM | 33.4 |
| **Total** |  | **113.9** |

All packages are delivered, all deadlines are met, and total mileage is below 140 miles.

## Major Components

### Time Utility Functions

The program includes simple helper functions for converting between `HH:MM` strings and integer minute values. This avoids the need for the `datetime` module.

Key functions:

- `time_to_minutes()`
- `minutes_to_time_str()`
- `minutes_since_8am()`

### Custom Hash Table

The `HashTable` class stores package records by package ID.

Supported operations:

- `insert()`
- `lookup()`
- `update_fields()`

Package records include fields such as address, city, ZIP code, deadline, weight, status, status time, delivery time, truck assignment, and special notes.

### Distance Map

The program stores locations in `LOCATIONS` and distances in a lower-triangular matrix named `LOWER_TRI`. The `build_distance_map()` function converts this matrix into a full bidirectional distance map so distances can be looked up in either direction.

### Package Loading

The `load_packages()` function inserts all 40 package records into the custom hash table and adds special handling for package 9's wrong-address condition.

### Truck Routing

The `Truck` class stores:

- Truck ID
- Departure time
- Assigned package IDs
- Route mileage
- Finish time
- Route stops

The `create_trucks()` function defines the package loading plan for each truck.

### Route Simulation

The `run_truck_route()` function simulates each truck's delivery route. It selects packages based on deadline priority, feasibility, distance, and slack time.

The route simulation accounts for:

- Truck departure time
- Delayed package availability
- Truck 2-only package constraints
- Package 9 address correction timing
- Travel time at 18 miles per hour
- Delivery status updates

### Validation

After routing, the program validates that:

- Every package is delivered
- All deadline packages are delivered on time

Validation functions:

- `validate_all_delivered()`
- `validate_deadlines()`

If validation fails, the program raises a runtime error.

## Algorithm Summary

The routing approach uses a constrained nearest-neighbor style selection.

For each truck, the program repeatedly selects the next feasible package using a priority score based on:

1. Deadline rank
2. Whether the projected arrival would be late
3. Distance from the current location
4. Remaining slack time before the deadline

This balances deadline urgency with route efficiency.

## Complexity Analysis

Let `n` be the number of packages assigned to a truck.

### Hash Table

- Insert: average `O(1)`
- Lookup: average `O(1)`
- Update: average `O(1)`

Because chaining is used, worst-case operations can degrade to `O(n)` if many keys collide, but average performance is constant time with a suitable table capacity.

### Route Selection

For each delivery, the algorithm scans the remaining packages to select the next feasible package. This results in approximately:

```text
O(n^2)
```

per truck in the worst case.

Because there are only 40 packages total, this approach is efficient for the project requirements.

### Space Complexity

The main storage structures are the package hash table, distance map, and truck route data.

Overall space complexity is approximately:

```text
O(p + l^2)
```

where:

- `p` is the number of packages
- `l` is the number of delivery locations

## Special Package Rules Handled

| Package(s) | Rule |
|---|---|
| 6, 25, 28, 32 | Delayed until 9:05 AM |
| 3, 18, 36, 38 | Can only be on truck 2 |
| 9 | Wrong address corrected at 10:20 AM |
| 13, 15, 19 | Delivery grouping requirement noted in package comments |
| 14, 15, 16, 19, 20 | Loaded together/near related grouped deadline constraints |

## Example Output

At startup, the program prints a completion summary similar to:

```text
DELIVERY RUN COMPLETE (no runtime errors expected)
Truck 1 finished: 9:53 AM | Miles: 34.0
Truck 2 finished: 11:38 AM | Miles: 46.5
Truck 3 finished: 11:44 AM | Miles: 33.4
TOTAL MILEAGE: 113.9 (must be < 140)
```

It then prints package snapshots at selected times and opens the interactive menu.

## Notes

- Input times should use 24-hour format, such as `08:45`, `09:10`, or `12:30`.
- Displayed times are formatted as 12-hour AM/PM values.
- The program assumes a truck speed of 18 miles per hour.
- End-of-day (`EOD`) deadlines are treated as 5:00 PM.
- The program is self-contained and does not read external CSV files.

## Author

Brandon Wilkinson
