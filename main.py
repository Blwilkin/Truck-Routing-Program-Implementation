# Author: Brandon Wilkinson
# Student ID: 010223283
# Title: Task 2: WGUPS Routing Program Implementation


# Simple time utilities (no datetime required)
def time_to_minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def minutes_to_time_str(total_minutes: int) -> str:
    h = total_minutes // 60
    m = total_minutes % 60
    suffix = "AM" if h < 12 else "PM"
    display_h = h % 12
    if display_h == 0:
        display_h = 12
    return f"{display_h}:{m:02d} {suffix}"


def minutes_since_8am(hhmm: str) -> int:
    return time_to_minutes(hhmm) - time_to_minutes("08:00")


# Custom Hash Table
class HashTable:
    def __init__(self, capacity=97):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]

    def _hash(self, key: int) -> int:
        return key % self.capacity

    # Insertion function taking package ID as input and inserting required components
    def insert(self, package_id: int, address: str, deadline: str, city: str, zip_code: str,
               weight: int, status: str, status_time_minutes: int):
        idx = self._hash(package_id)

        for i, (k, v) in enumerate(self.buckets[idx]):
            if k == package_id:
                self.buckets[idx][i] = (package_id, {
                    "package_id": package_id,
                    "address": address,
                    "deadline": deadline,
                    "city": city,
                    "zip": zip_code,
                    "weight": weight,
                    "status": status,
                    "status_time": status_time_minutes
                })
                return

        self.buckets[idx].append((package_id, {
            "package_id": package_id,
            "address": address,
            "deadline": deadline,
            "city": city,
            "zip": zip_code,
            "weight": weight,
            "status": status,
            "status_time": status_time_minutes
        }))

    # Lookup function taking package ID as input and returning required components
    def lookup(self, package_id: int):
        idx = self._hash(package_id)
        for k, v in self.buckets[idx]:
            if k == package_id:
                return v
        return None

    def update_fields(self, package_id: int, **kwargs):
        record = self.lookup(package_id)
        if record is None:
            return
        for key, val in kwargs.items():
            record[key] = val


# Data: Locations + Distance Table
HUB = "Western Governors University (HUB) 4001 South 700 East, Salt Lake City, UT 84107"

LOCATIONS = [
    HUB,
    "International Peace Gardens 1060 Dalton Ave S (84104)",
    "Sugar House Park 1330 2100 S (84106)",
    "Taylorsville-Bennion Heritage City Gov Off 1488 4800 S (84123)",
    "Salt Lake City Division of Health Services 177 W Price Ave (84115)",
    "South Salt Lake Public Works 195 W Oakland Ave (84115)",
    "Salt Lake City Streets and Sanitation 2010 W 500 S (84104)",
    "Deker Lake 2300 Parkway Blvd (84119)",
    "Salt Lake City Ottinger Hall 233 Canyon Rd (84103)",
    "Columbus Library 2530 S 500 E (84106)",
    "Taylorsville City Hall 2600 Taylorsville Blvd (84118)",
    "South Salt Lake Police 2835 Main St (84115)",
    "Council Hall 300 State St (84103)",
    "Redwood Park 3060 Lester St (84119)",
    "Salt Lake County Mental Health 3148 S 1100 W (84119)",
    "Salt Lake County/United Police Dept 3365 S 900 W (84119)",
    "West Valley Prosecutor 3575 W Valley Central Station bus Loop (84119)",
    "Housing Auth. of Salt Lake County 3595 Main St (84115)",
    "Utah DMV Administrative Office 380 W 2880 S (84115)",
    "Third District Juvenile Court 410 S State St (84111)",
    "Cottonwood Regional Softball Complex 4300 S 1300 E (84117)",
    "Holiday City Office 4580 S 2300 E (84117)",
    "Murray City Museum 5025 State St (84107)",
    "Valley Regional Softball Complex 5100 South 2700 West (84118)",
    "City Center of Rock Springs 5383 S 900 East #104 (84117)",
    "Rice Terrace Pavilion Park 600 E 900 South (84105)",
    "Wheeler Historic Farm 6351 South 900 East (84121)"
]

LOWER_TRI = [
    [0.0],
    [7.2, 0.0],
    [3.8, 7.1, 0.0],
    [11.0, 6.4, 9.2, 0.0],
    [2.2, 6.0, 4.4, 5.6, 0.0],
    [3.5, 4.8, 2.8, 6.9, 1.9, 0.0],
    [10.9, 1.6, 8.6, 8.6, 7.9, 6.3, 0.0],
    [8.6, 2.8, 6.3, 4.0, 5.1, 4.3, 4.0, 0.0],
    [7.6, 4.8, 5.3, 11.1, 7.5, 4.5, 4.2, 7.7, 0.0],
    [2.8, 6.3, 1.6, 7.3, 2.6, 1.5, 8.0, 9.3, 4.8, 0.0],
    [6.4, 7.3, 10.4, 1.0, 6.5, 8.7, 8.6, 4.6, 11.9, 9.4, 0.0],
    [3.2, 5.3, 3.0, 6.4, 1.5, 0.8, 6.9, 4.8, 4.7, 1.1, 7.3, 0.0],
    [7.6, 4.8, 5.3, 11.1, 7.5, 4.5, 4.2, 7.7, 0.6, 5.1, 12.0, 4.7, 0.0],
    [5.2, 3.0, 6.5, 3.9, 3.2, 3.9, 4.2, 1.6, 7.6, 4.6, 4.9, 3.5, 7.3, 0.0],
    [4.4, 4.6, 5.6, 4.3, 2.4, 3.0, 8.0, 3.3, 7.8, 3.7, 5.2, 2.6, 7.8, 1.3, 0.0],
    [3.7, 4.5, 5.8, 4.4, 2.7, 3.8, 5.8, 3.4, 6.6, 4.0, 5.4, 2.9, 6.6, 1.5, 0.6, 0.0],
    [7.6, 7.4, 5.7, 7.2, 1.4, 5.7, 7.2, 3.1, 7.2, 6.7, 8.1, 6.3, 7.2, 4.0, 6.4, 5.6, 0.0],
    [2.0, 6.0, 4.1, 5.3, 0.5, 1.9, 7.7, 5.1, 5.9, 2.3, 6.2, 1.2, 5.9, 3.2, 2.4, 1.6, 7.1, 0.0],
    [3.6, 5.0, 3.6, 6.0, 1.7, 1.1, 6.6, 4.6, 5.4, 1.8, 6.9, 1.0, 5.4, 3.0, 2.2, 1.7, 6.1, 1.6, 0.0],
    [6.5, 4.8, 4.3, 10.6, 6.5, 3.5, 3.2, 6.7, 1.0, 4.1, 11.5, 3.7, 1.0, 6.9, 6.8, 6.4, 7.2, 4.9, 4.4, 0.0],
    [1.9, 9.5, 3.3, 5.9, 3.2, 4.9, 11.2, 8.1, 8.5, 3.8, 6.9, 4.1, 8.5, 6.2, 5.3, 4.9, 10.6, 3.0, 4.6, 7.5, 0.0],
    [3.4, 10.9, 5.0, 7.4, 5.2, 6.9, 12.7, 10.4, 10.3, 5.8, 8.3, 6.2, 10.3, 8.2, 7.4, 6.9, 12.0, 5.0, 6.6, 9.3, 2.0, 0.0],
    [2.4, 8.3, 6.1, 4.7, 2.5, 4.2, 10.0, 7.8, 7.8, 4.3, 4.1, 3.4, 7.8, 5.5, 4.6, 4.2, 9.4, 2.3, 3.9, 6.8, 2.9, 4.4, 0.0],
    [6.4, 6.9, 9.7, 0.6, 6.0, 9.0, 8.2, 4.2, 11.5, 7.8, 0.4, 6.9, 11.5, 4.4, 4.8, 5.6, 7.5, 5.5, 6.5, 11.4, 6.4, 7.9, 4.5, 0.0],
    [2.4, 10.0, 6.1, 6.4, 4.2, 5.9, 11.7, 9.5, 9.5, 4.8, 4.9, 5.2, 9.5, 7.2, 6.3, 5.9, 11.1, 4.0, 5.6, 8.5, 2.8, 3.4, 1.7, 5.4, 0.0],
    [5.0, 4.4, 2.8, 10.1, 5.4, 3.5, 5.1, 6.2, 2.8, 3.2, 11.0, 3.7, 2.8, 6.4, 6.5, 5.7, 6.2, 5.1, 4.3, 1.8, 6.0, 7.9, 6.8, 10.6, 7.0, 0.0],
    [3.6, 13.0, 7.4, 10.1, 5.5, 7.2, 14.2, 10.7, 14.1, 6.0, 6.8, 6.4, 14.1, 10.5, 8.8, 8.4, 13.6, 5.2, 6.9, 13.1, 4.1, 4.7, 3.1, 7.8, 1.3, 8.3, 0.0]
]


def build_distance_map():
    dist = {}
    for a in LOCATIONS:
        dist[a] = {}
    n = len(LOCATIONS)
    for i in range(n):
        for j in range(i + 1):
            d = LOWER_TRI[i][j]
            ai = LOCATIONS[i]
            aj = LOCATIONS[j]
            dist[ai][aj] = d
            dist[aj][ai] = d
    return dist


# Package Data
def load_packages(table: HashTable):
    at_hub_time = time_to_minutes("08:00")

    packages = [
        (1, "195 W Oakland Ave", "10:30 AM", "Salt Lake City", "84115", 21, ""),
        (2, "2530 S 500 E", "EOD", "Salt Lake City", "84106", 44, ""),
        (3, "233 Canyon Rd", "EOD", "Salt Lake City", "84103", 2, "Can only be on truck 2"),
        (4, "380 W 2880 S", "EOD", "Salt Lake City", "84115", 4, ""),
        (5, "410 S State St", "EOD", "Salt Lake City", "84111", 5, ""),
        (6, "3060 Lester St", "10:30 AM", "West Valley City", "84119", 88, "Delayed on flight---will not arrive to depot until 9:05 am"),
        (7, "1330 2100 S", "EOD", "Salt Lake City", "84106", 8, ""),
        (8, "300 State St", "EOD", "Salt Lake City", "84103", 9, ""),
        (9, "300 State St", "EOD", "Salt Lake City", "84103", 2, "Wrong address listed"),
        (10, "600 E 900 South", "EOD", "Salt Lake City", "84105", 1, ""),
        (11, "2600 Taylorsville Blvd", "EOD", "Salt Lake City", "84118", 1, ""),
        (12, "3575 W Valley Central Station bus Loop", "EOD", "West Valley City", "84119", 1, ""),
        (13, "2010 W 500 S", "10:30 AM", "Salt Lake City", "84104", 2, ""),
        (14, "4300 S 1300 E", "10:30 AM", "Millcreek", "84117", 88, "Must be delivered with 15, 19"),
        (15, "4580 S 2300 E", "9:00 AM", "Holladay", "84117", 4, ""),
        (16, "4580 S 2300 E", "10:30 AM", "Holladay", "84117", 88, "Must be delivered with 13, 19"),
        (17, "3148 S 1100 W", "EOD", "Salt Lake City", "84119", 2, ""),
        (18, "1488 4800 S", "EOD", "Salt Lake City", "84123", 6, "Can only be on truck 2"),
        (19, "177 W Price Ave", "EOD", "Salt Lake City", "84115", 37, ""),
        (20, "3595 Main St", "10:30 AM", "Salt Lake City", "84115", 37, "Must be delivered with 13, 15"),
        (21, "3595 Main St", "EOD", "Salt Lake City", "84115", 3, ""),
        (22, "6351 South 900 East", "EOD", "Murray", "84121", 2, ""),
        (23, "5100 South 2700 West", "EOD", "Salt Lake City", "84118", 5, ""),
        (24, "5025 State St", "EOD", "Murray", "84107", 7, ""),
        (25, "5383 South 900 East #104", "10:30 AM", "Salt Lake City", "84117", 7, "Delayed on flight---will not arrive to depot until 9:05 am"),
        (26, "5383 South 900 East #104", "EOD", "Salt Lake City", "84117", 25, ""),
        (27, "1060 Dalton Ave S", "EOD", "Salt Lake City", "84104", 5, ""),
        (28, "2835 Main St", "EOD", "Salt Lake City", "84115", 7, "Delayed on flight---will not arrive to depot until 9:05 am"),
        (32, "3365 S 900 W", "EOD", "Salt Lake City", "84119", 1, "Delayed on flight---will not arrive to depot until 9:05 am"),
        (29, "1330 2100 S", "10:30 AM", "Salt Lake City", "84106", 2, ""),
        (30, "300 State St", "10:30 AM", "Salt Lake City", "84103", 1, ""),
        (31, "3365 S 900 W", "10:30 AM", "Salt Lake City", "84119", 1, ""),
        (33, "2530 S 500 E", "EOD", "Salt Lake City", "84106", 1, ""),
        (34, "4580 S 2300 E", "10:30 AM", "Holladay", "84117", 2, ""),
        (35, "1060 Dalton Ave S", "EOD", "Salt Lake City", "84104", 88, ""),
        (36, "2300 Parkway Blvd", "EOD", "West Valley City", "84119", 88, "Can only be on truck 2"),
        (37, "410 S State St", "10:30 AM", "Salt Lake City", "84111", 2, ""),
        (38, "410 S State St", "EOD", "Salt Lake City", "84111", 9, "Can only be on truck 2"),
        (39, "2010 W 500 S", "EOD", "Salt Lake City", "84104", 9, ""),
        (40, "380 W 2880 S", "10:30 AM", "Salt Lake City", "84115", 45, "")
    ]

    for pid, addr, dl, city, z, w, note in packages:
        table.insert(pid, addr, dl, city, z, w, "At Hub", at_hub_time)
        table.update_fields(pid, note=note)

        if pid == 9:
            table.update_fields(
                9,
                wrong_address="300 State St",
                wrong_city="Salt Lake City",
                wrong_zip="84103",
                corrected_address="410 S State St",
                corrected_city="Salt Lake City",
                corrected_zip="84111",
                address_correction_time=time_to_minutes("10:20")
            )


# Truck + Routing Simulation
class Truck:
    def __init__(self, truck_id: int, departure_time: int, package_ids: list):
        self.truck_id = truck_id
        self.departure_time = departure_time
        self.package_ids = package_ids[:]
        self.route_miles = 0.0
        self.finish_time = departure_time
        self.route_stops = []


def canonicalize_address(text: str) -> str:
    s = text.lower().strip()

    for ch in [",", ".", "(", ")", "-"]:
        s = s.replace(ch, " ")

    s = s.replace("#", " ")

    s = f" {s} "
    replacements = {
        " north ": " n ",
        " south ": " s ",
        " east ": " e ",
        " west ": " w ",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)

    s = " ".join(s.split())
    return s


def normalize_address_to_location(address: str) -> str:
    addr_norm = canonicalize_address(address)

    if "4001 s 700 e" in addr_norm or "hub" in addr_norm:
        return HUB

    for loc in LOCATIONS:
        loc_norm = canonicalize_address(loc)

        if addr_norm in loc_norm or loc_norm in addr_norm:
            return loc

        addr_tokens = set(addr_norm.split())
        loc_tokens = set(loc_norm.split())

        if addr_tokens and addr_tokens.issubset(loc_tokens):
            return loc

    raise ValueError(f"Address '{address}' could not be mapped to a known location.")


def deadline_rank(deadline: str) -> int:
    if deadline == "9:00 AM":
        return 0
    if deadline == "10:30 AM":
        return 1
    return 2


def deadline_to_minutes(deadline: str) -> int:
    if deadline == "9:00 AM":
        return time_to_minutes("09:00")
    if deadline == "10:30 AM":
        return time_to_minutes("10:30")
    return time_to_minutes("17:00")


def is_delayed(pid: int) -> bool:
    return pid in (6, 25, 28, 32)


def available_time_for(pid: int) -> int:
    if is_delayed(pid):
        return time_to_minutes("09:05")
    return time_to_minutes("08:00")


def is_truck2_only(pid: int) -> bool:
    return pid in (3, 18, 36, 38)


def fix_pkg9_if_needed(packages: HashTable, current_time: int):
    rec9 = packages.lookup(9)
    if not rec9:
        return

    correction_time = rec9.get("address_correction_time", time_to_minutes("10:20"))

    if current_time >= correction_time:
        if rec9["address"] != rec9["corrected_address"]:
            packages.update_fields(
                9,
                address=rec9["corrected_address"],
                city=rec9["corrected_city"],
                zip=rec9["corrected_zip"]
            )


def feasible_for_truck(packages: HashTable, pid: int, truck: Truck, current_time: int) -> bool:
    if is_truck2_only(pid) and truck.truck_id != 2:
        return False
    if current_time < available_time_for(pid):
        return False
    if pid == 9 and current_time < time_to_minutes("10:20"):
        return False
    return True


def travel_minutes(miles: float) -> int:
    return int(round(miles * (10.0 / 3.0)))


def select_next_package(distances, packages: HashTable, current_loc: str, remaining_ids: list, truck: Truck, current_time: int):
    feasible = []

    for pid in remaining_ids:
        if feasible_for_truck(packages, pid, truck, current_time):
            rec = packages.lookup(pid)
            addr = rec["address"]
            dest = normalize_address_to_location(addr)
            dist = distances[current_loc][dest]
            projected_arrival = current_time + travel_minutes(dist)
            deadline_minutes = deadline_to_minutes(rec["deadline"])

            lateness = max(0, projected_arrival - deadline_minutes)
            slack = deadline_minutes - projected_arrival

            # Priority:
            # 1) earlier deadline class
            # 2) anything that would be late first
            # 3) shorter distance
            # 4) tighter slack
            score = (
                deadline_rank(rec["deadline"]),
                lateness,
                dist,
                slack
            )

            feasible.append((score, pid, dist))

    if not feasible:
        return None, None

    feasible.sort(key=lambda x: x[0])
    _, best_pid, best_dist = feasible[0]
    return best_pid, best_dist


def total_mileage(trucks: list) -> float:
    return sum(t.route_miles for t in trucks)


def package_address_at_time(packages: HashTable, pid: int, query_time: int):
    rec = packages.lookup(pid)
    if not rec:
        return None, None, None

    if pid == 9:
        correction_time = rec.get("address_correction_time", time_to_minutes("10:20"))
        if query_time < correction_time:
            return (
                rec.get("wrong_address", rec["address"]),
                rec.get("wrong_city", rec["city"]),
                rec.get("wrong_zip", rec["zip"])
            )

    return rec["address"], rec["city"], rec["zip"]


def package_status_at_time(packages: HashTable, pid: int, query_time: int):
    rec = packages.lookup(pid)
    if not rec:
        return "NOT FOUND"

     # Delayed packages are still in flight until 9:05 AM.
    if is_delayed(pid) and query_time < time_to_minutes("09:05"):
            return "In Flight to Hub"

    delivered_time = rec.get("delivered_time", None)
    enroute_time = rec.get("enroute_time", None)

    if delivered_time is not None and query_time >= delivered_time:
        return f"Delivered at {minutes_to_time_str(delivered_time)}"

    if enroute_time is not None and query_time >= enroute_time:
        return f"En Route (departed {minutes_to_time_str(enroute_time)})"

    if pid == 9 and query_time < rec.get("address_correction_time", time_to_minutes("10:20")):
        return "At Hub (wrong address; correction available at 10:20 AM)"

    return "At Hub"


def finalize_timeline_fields(packages: HashTable):
    for pid in range(1, 41):
        rec = packages.lookup(pid)
        if not rec:
            continue

        if rec.get("enroute_time") is None:
            if rec.get("truck") == 3:
                rec["enroute_time"] = time_to_minutes("09:05")
            elif rec.get("truck") in (1, 2):
                rec["enroute_time"] = time_to_minutes("08:00")

        if rec["status"] == "Delivered" and rec.get("delivered_time") is None:
            rec["delivered_time"] = rec["status_time"]


def validate_all_delivered(packages: HashTable):
    undelivered = []

    for pid in range(1, 41):
        rec = packages.lookup(pid)
        if rec is None:
            undelivered.append(f"{pid} missing")
        elif rec.get("status") != "Delivered":
            undelivered.append(f"{pid} ({rec['status']})")

    if undelivered:
        raise RuntimeError("Undelivered packages found: " + ", ".join(undelivered))


def validate_deadlines(packages: HashTable):
    late = []

    for pid in range(1, 41):
        rec = packages.lookup(pid)
        if not rec:
            continue
        if rec["deadline"] != "EOD":
            delivered_time = rec.get("delivered_time")
            deadline_time = deadline_to_minutes(rec["deadline"])
            if delivered_time is None or delivered_time > deadline_time:
                late.append(
                    f"Package {pid} deadline {rec['deadline']} delivered "
                    f"{minutes_to_time_str(delivered_time) if delivered_time is not None else 'NOT DELIVERED'}"
                )

    if late:
        raise RuntimeError("Deadline packages delivered late:\n" + "\n".join(late))


def set_enroute(packages: HashTable, pid: int, truck_id: int, depart_time: int):
    packages.update_fields(
        pid,
        status="En Route",
        status_time=depart_time,
        truck=truck_id,
        enroute_time=depart_time
    )


def set_delivered(packages: HashTable, pid: int, delivered_time: int):
    packages.update_fields(
        pid,
        status="Delivered",
        status_time=delivered_time,
        delivered_time=delivered_time
    )


def run_truck_route(distances, packages: HashTable, truck: Truck):
    current_time = truck.departure_time
    current_loc = HUB

    for pid in truck.package_ids:
        actual_enroute_time = max(truck.departure_time, available_time_for(pid))
        set_enroute(packages, pid, truck.truck_id, actual_enroute_time)

    remaining = truck.package_ids[:]
    truck.route_stops = [(HUB, current_time)]

    while remaining:
        fix_pkg9_if_needed(packages, current_time)

        next_pid, dist = select_next_package(
            distances, packages, current_loc, remaining, truck, current_time
        )

        if next_pid is None:
            future_times = []

            for pid in remaining:
                future_times.append(available_time_for(pid))
                if pid == 9:
                    future_times.append(time_to_minutes("10:20"))

            later_times = [t for t in future_times if t > current_time]

            if not later_times:
                undelivered = []
                for pid in remaining:
                    rec = packages.lookup(pid)
                    undelivered.append(f"{pid}:{rec['address']}")
                raise RuntimeError(
                    f"Truck {truck.truck_id} is stuck at {minutes_to_time_str(current_time)}. "
                    f"Remaining packages: {', '.join(undelivered)}"
                )

            current_time = min(later_times)
            fix_pkg9_if_needed(packages, current_time)
            continue

        rec = packages.lookup(next_pid)
        next_addr = rec["address"]
        next_loc = normalize_address_to_location(next_addr)

        current_time += travel_minutes(dist)
        truck.route_miles += dist
        current_loc = next_loc
        truck.route_stops.append((current_loc, current_time))

        set_delivered(packages, next_pid, current_time)
        remaining.remove(next_pid)

    truck.finish_time = current_time


# Loading plan
def create_trucks():
    # Truck 1:
    # Keep the required grouped packages together and only a small number of extra deadline stops.
    t1_pkgs = [
        1, 13, 14, 15, 16, 19, 20, 29,
        7, 10, 21, 33
    ]

    # Truck 2:
    # Handles delayed deadline packages and the rest of the non-group 10:30 packages.
    t2_pkgs = [
        6, 25, 30, 31, 34, 37, 40, 38,
        3, 18, 36, 12, 17, 27, 35, 39
    ]

    # Truck 3:
    # Remaining mostly EOD packages plus package 9.
    t3_pkgs = [
        2, 4, 5, 8, 9, 11, 22, 23,
        24, 26, 28, 32
    ]

    t1 = Truck(1, time_to_minutes("08:00"), t1_pkgs)
    t2 = Truck(2, time_to_minutes("09:05"), t2_pkgs)
    t3 = Truck(3, time_to_minutes("08:00"), t3_pkgs)

    return t1, t2, t3


# CLI + Snapshot printing
def print_package_record(packages: HashTable, pid: int, query_time: int):
    rec = packages.lookup(pid)
    if not rec:
        print("Package not found.")
        return

    address, city, zip_code = package_address_at_time(packages, pid, query_time)
    status_str = package_status_at_time(packages, pid, query_time)

    print(
        f"Package {pid}: {address}, {city}, UT {zip_code} | "
        f"Deadline: {rec['deadline']} | Weight: {rec['weight']} | Status: {status_str}"
    )


def print_truck_snapshot(packages: HashTable, truck: Truck, query_time: int):
    print(f"\nTRUCK {truck.truck_id} (Loaded packages):")
    for pid in truck.package_ids:
        rec = packages.lookup(pid)
        address, city, zip_code = package_address_at_time(packages, pid, query_time)
        status_str = package_status_at_time(packages, pid, query_time)
        print(
            f"  {pid:2d} | {address:<35} | Deadline {rec['deadline']:<7} | {status_str}"
        )


def print_all_trucks_snapshot(packages: HashTable, trucks: list, query_time: int):
    print("\n" + "=" * 72)
    print(f"STATUS SNAPSHOT at {minutes_to_time_str(query_time)}")
    print("=" * 72)
    for t in trucks:
        print_truck_snapshot(packages, t, query_time)
    print("=" * 72 + "\n")


def interface_loop(packages: HashTable, trucks: list):
    while True:
        print("WGUPS Routing Program")
        print("1) Lookup package by ID at a time")
        print("2) View ALL packages by truck at a time")
        print("3) View total mileage (all trucks)")
        print("4) Exit")
        choice = input("Select an option: ").strip()

        if choice == "1":
            pid = int(input("Enter package ID (1-40): ").strip())
            t = input("Enter time (HH:MM 24-hr, e.g., 09:10): ").strip()
            query_time = time_to_minutes(t)
            print_package_record(packages, pid, query_time)
            print()

        elif choice == "2":
            t = input("Enter time (HH:MM 24-hr, e.g., 08:45): ").strip()
            query_time = time_to_minutes(t)
            print_all_trucks_snapshot(packages, trucks, query_time)

        elif choice == "3":
            print(f"\nTruck 1 miles: {trucks[0].route_miles:.1f}")
            print(f"Truck 2 miles: {trucks[1].route_miles:.1f}")
            print(f"Truck 3 miles: {trucks[2].route_miles:.1f}")
            print(f"TOTAL miles  : {total_mileage(trucks):.1f}\n")

        elif choice == "4":
            break
        else:
            print("Invalid selection.\n")


# Main execution
def main():
    distances = build_distance_map()
    packages = HashTable()
    load_packages(packages)

    t1, t2, t3 = create_trucks()

    # Truck 1 leaves first
    run_truck_route(distances, packages, t1)

    # Truck 2 cannot leave before 9:05 because it carries delayed packages
    run_truck_route(distances, packages, t2)

    # Truck 3 can only leave when a driver is free and after 9:05
    first_driver_free = min(t1.finish_time, t2.finish_time)
    t3.departure_time = max(time_to_minutes("09:05"), first_driver_free)

    run_truck_route(distances, packages, t3)

    finalize_timeline_fields(packages)
    validate_all_delivered(packages)
    validate_deadlines(packages)

    trucks = [t1, t2, t3]

    print("\nDELIVERY RUN COMPLETE (no runtime errors expected)")
    print(f"Truck 1 finished: {minutes_to_time_str(t1.finish_time)} | Miles: {t1.route_miles:.1f}")
    print(f"Truck 2 finished: {minutes_to_time_str(t2.finish_time)} | Miles: {t2.route_miles:.1f}")
    print(f"Truck 3 finished: {minutes_to_time_str(t3.finish_time)} | Miles: {t3.route_miles:.1f}")
    print(f"TOTAL MILEAGE: {total_mileage(trucks):.1f} (must be < 140)\n")

    print_all_trucks_snapshot(packages, trucks, time_to_minutes("08:45"))
    print_all_trucks_snapshot(packages, trucks, time_to_minutes("09:00"))
    print_all_trucks_snapshot(packages, trucks, time_to_minutes("10:00"))
    print_all_trucks_snapshot(packages, trucks, time_to_minutes("12:30"))

    interface_loop(packages, trucks)


if __name__ == "__main__":
    main()