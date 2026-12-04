import math
import os
import time
import msvcrt

from matplotlib.pylab import number
G = 6.67430e-11
MAX_ATTEMPTS = 3

CELESTIAL_BODIES = {
	"Earth": {"mass": 5.972e24, "radius": 6.371e6},
	"Moon": {"mass": 7.342e22, "radius": 1.737e6},
	"Mars": {"mass": 6.417e23, "radius": 3.389e6},
	"Venus": {"mass": 4.867e24, "radius": 6.052e6},
}

MISSIONS = [
	{"body": "Earth", "altitude": 400, "hint": True},
	{"body": "Moon", "altitude": 100, "hint": True},
	{"body": "Mars", "altitude": 250, "hint": True},
	{"body": "Venus", "altitude": 300, "hint": False},
]

# One list of run records per leaderboard. Each record is a dictionary with three keys:
# {"name": "Ron", "score": 100, "time": 41.27}   (time in raw seconds for sorting)
# Scores are not saved in this version, for a future project addition.
LEADERBOARDS = {
	"Full Game": [],
	"Earth": [],
	"Moon": [],
	"Mars": [],
	"Venus": [],
}


def orbital_velocity(body_name, altitude_km):
	"""Return circular orbital velocity in km/s."""
	body = CELESTIAL_BODIES[body_name]
	distance_m = body["radius"] + altitude_km * 1000
	velocity_mps = math.sqrt(G * body["mass"] / distance_m)
	return velocity_mps / 1000


def format_velocity(velocity):
	return f"{velocity:.2f} km/s"


def read_velocity():
	while True:
		answer = input("Enter launch velocity in km/s: ").strip()
		try:
			velocity = float(answer)
			if velocity <= 0:
				raise ValueError
			return velocity
		except ValueError:
			print("Please enter a positive number, such as 7.7.")


def result_for_difference(percent_difference):
	if percent_difference <= 2:
		return "PERFECT ORBIT", 100
	if percent_difference <= 5:
		return "STABLE ORBIT", 75
	if percent_difference <= 10:
		return "UNSTABLE ORBIT", 40
	return "MISSION FAILED", 0


def play_mission(number, mission):
	body_name = mission["body"]
	altitude = mission["altitude"]
	ideal_velocity = orbital_velocity(body_name, altitude)

	print("=" * 42)
	print(f"MISSION {number} - {body_name.upper()}")
	print("=" * 42)
	print(f"Altitude above surface: {altitude} km")
	print("Your spacecraft has three launch attempts.")

	if mission["hint"]:
		print("Hint: circular orbital velocity depends on mass and distance.")

	# Clock starts when the mission starts, after the briefing above.
	start_time = time.perf_counter()

	for attempt in range(1, MAX_ATTEMPTS + 1):
		print(f"\nAttempt {attempt} of {MAX_ATTEMPTS}")
		velocity = read_velocity()
		percent_difference = abs(velocity - ideal_velocity) / ideal_velocity * 100
		outcome, points = result_for_difference(percent_difference)

		print("Calculating trajectory...")
		print(f"Result: {outcome}")
		print(f"Your velocity: {format_velocity(velocity)}")
		print(f"Difference from ideal: {percent_difference:.1f}%")

		if outcome != "MISSION FAILED":
			print(f"Mission points: {points}")
			mission_time = time.perf_counter() - start_time
			return points, mission_time

		if attempt < MAX_ATTEMPTS:
			print("Adjust your velocity and try again.")

	print(f"The ideal velocity was {format_velocity(ideal_velocity)}.")
	mission_time = time.perf_counter() - start_time
	return 0, mission_time

def clear_screen():
	os.system('cls' if os.name == 'nt' else 'clear')

def show_intro():
	clear_screen()
	print("=" * 42)
	print("                 O R B I T")
	print("=" * 42)
	print("Pilot your spacecraft into stable orbits.")
	print("\n[1] INSTRUCTIONS\n[2] PLAY GAME\n[3] LEADERBOARD\n[4] EXIT\n")	

def ask_name():
	"""Ask for a player name until a non-empty one is entered."""
	while True:
		name = input("Enter player name: ").strip()
		if name != "":
			return name
		print("Name cannot be empty.")


def format_time(seconds):
	"""Turn raw seconds (e.g. 192.56) into MM:SS.cs (e.g. 03:12.56)."""
	# Work in whole hundredths so rounding can never show "60.00" seconds.
	total_hundredths = round(seconds * 100)
	minutes, leftover = divmod(total_hundredths, 6000)   # 6000 hundredths = 1 minute
	secs, hundredths = divmod(leftover, 100)
	return f"{minutes:02d}:{secs:02d}.{hundredths:02d}"


def record_run(board_name, player_name, score, run_time):
	"""Add one run to a leaderboard. Failed runs (score 0) are not recorded."""
	if score == 0:
		return
	record = {"name": player_name, "score": score, "time": run_time}
	LEADERBOARDS[board_name].append(record)


def comes_before(a, b):
	"""Return True if record a should be ranked at or above record b."""
	if a["score"] != b["score"]:
		return a["score"] > b["score"]      # 1. higher score first
	if a["time"] != b["time"]:
		return a["time"] < b["time"]        # 2. then faster time first
	if a["name"] != b["name"]:
		return a["name"] < b["name"]        # 3. then alphabetical (case-sensitive)
	return True                             # 4. fully equal: keep left first (stable)


def merge(left, right):
	"""Merge two already-sorted lists into one sorted list."""
	merged = []
	i = 0   # position in left
	j = 0   # position in right
	while i < len(left) and j < len(right):
		if comes_before(left[i], right[j]):
			merged.append(left[i])
			i += 1
		else:
			merged.append(right[j])
			j += 1
	# One side has run out; whatever is left on the other side is already sorted.
	merged.extend(left[i:])
	merged.extend(right[j:])
	return merged


def merge_sort(records):
	"""Return a new list of records sorted best-first."""
	if len(records) <= 1:
		return records
	middle = len(records) // 2
	left = merge_sort(records[:middle])
	right = merge_sort(records[middle:])
	return merge(left, right)


def play_game():

	clear_screen()
	player_name = ask_name()
	clear_screen()
	print("=" * 42)
	print(f"Welcome, {player_name}! Prepare for your orbital missions.")
	print("=" * 42)
	time.sleep(4)

	score = 0
	mission_number = 1

	print("Scoring:")
	print("  0-2% difference   PERFECT ORBIT   +100")
	print("  2-5% difference   STABLE ORBIT      +75")
	print("  5-10% difference  UNSTABLE ORBIT    +40")
	print("  Over 10%          MISSION FAILED      0")
	print("=" * 42)
	print("\nget ready to launch!\n")
	time.sleep(3)
	print("3...")
	time.sleep(1)
	print("2...")
	time.sleep(1)
	print("1...")
	time.sleep(1)
	print("LIFTOFF!\n")
	time.sleep(2)
	clear_screen()

	# Total time = sum of mission times, so briefings are excluded
	# (same rule as a single mission).
	total_time = 0

	for mission in MISSIONS:
		points, mission_time = play_mission(mission_number, mission)
		# Each full-game mission also counts on that body's own board.
		record_run(mission["body"], player_name, points, mission_time)
		score += points
		total_time += mission_time
		print(f"Current score: {score}")
		mission_number += 1

	record_run("Full Game", player_name, score, total_time)

	print("\n" + "=" * 42)
	print("MISSION COMPLETE")
	print(f"Final score: {score}/{len(MISSIONS) * 100}")
	print(f"Total time: {format_time(total_time)}")
	print("Orbital velocity is higher when gravity is stronger or")
	print("when the spacecraft is closer to the body's center.")
	print("=" * 42)
	print("\nPress any key to return...")
	msvcrt.getch()


def play_single_mission(index):
	"""Play one mission from MISSIONS and record it on that body's board."""
	mission = MISSIONS[index]
	clear_screen()
	player_name = ask_name()
	clear_screen()
	points, mission_time = play_mission(index + 1, mission)
	record_run(mission["body"], player_name, points, mission_time)
	print(f"Mission time: {format_time(mission_time)}")
	print("\nPress any key to return...")
	msvcrt.getch()


def show_leaderboard(board_name):
	"""Sort one board with merge sort and display it."""
	clear_screen()
	title = " ".join(board_name.upper()) + "   " + " ".join("LEADERBOARD")
	print("=" * 42)
	print(title.center(42))
	print("=" * 42)

	ranked = merge_sort(LEADERBOARDS[board_name])
	if len(ranked) == 0:
		print("No records yet.")
	else:
		rank = 1
		for record in ranked:
			print(f"{rank}. {record['name']} | SCORE: {record['score']} | {format_time(record['time'])}")
			rank += 1

	print("\nPress any key to return...")
	msvcrt.getch()


def linear_search(records, player_name):
	"""Linear search: check every record in order and return the
	positions (indexes) of all records whose name matches player_name."""
	found = []
	for index in range(len(records)):
		if records[index]["name"] == player_name:
			found.append(index)
	return found


def search_player():
	"""Ask for a name, then show that player's ranks on every board."""
	clear_screen()
	print("=" * 42)
	print("        S E A R C H   P L A Y E R")
	print("=" * 42)
	player_name = ask_name()
	print()

	total_found = 0
	for board_name in LEADERBOARDS:
		ranked = merge_sort(LEADERBOARDS[board_name])
		positions = linear_search(ranked, player_name)
		for index in positions:
			record = ranked[index]
			print(f"{board_name}: Rank {index + 1} | SCORE: {record['score']} | {format_time(record['time'])}")
			total_found += 1

	if total_found == 0:
		print(f"No records found for {player_name}.")

	print("\nPress any key to return...")
	msvcrt.getch()


def leaderboard_menu():
	# Maps the key pressed to the board it opens.
	board_choices = {
		"1": "Full Game",
		"2": "Earth",
		"3": "Moon",
		"4": "Mars",
		"5": "Venus",
	}
	while True:
		clear_screen()
		print("=" * 42)
		print("          L E A D E R B O A R D S")
		print("=" * 42)
		print("[1] Full Game\n[2] Earth\n[3] Moon\n[4] Mars\n[5] Venus\n[6] Search Player\n[7] Back to Main Menu\n")
		key = msvcrt.getch().decode('utf-8')
		if key == '7':
			break
		if key == '6':
			search_player()
		if key in board_choices:
			show_leaderboard(board_choices[key])

def play_menu():
	while True:
		clear_screen()
		print("=" * 42)
		print("            P L A Y   G A M E")
		print("=" * 42)
		print("[1] Full Game\n[2] Earth Mission\n[3] Moon Mission\n[4] Mars Mission\n[5] Venus Mission\n[6] Back to Main Menu\n")
		key = msvcrt.getch().decode('utf-8')
		if key == '1':
			play_game()
		elif key == '2':
			play_single_mission(0)
		elif key == '3':
			play_single_mission(1)
		elif key == '4':
			play_single_mission(2)
		elif key == '5':
			play_single_mission(3)
		elif key == '6':
			break

def ORBIT_menu():
	while True:
		show_intro()
		key = msvcrt.getch().decode('utf-8')
		if key == '1':
			clear_screen()
			print("Instructions:\n")
			print("1. Each mission requires you to enter a launch velocity.")
			print("2. The goal is to achieve a stable orbit around the celestial body.")
			print("3. You have three attempts per mission.")
			print("4. Your score depends on how close your velocity is to the ideal orbital velocity.")
			time.sleep(8)
			print("\nPress any key to return to the main menu...")
			msvcrt.getch()
		elif key == '2':
			play_menu()
		elif key == '3':
			leaderboard_menu()
		elif key == '4':
			print("Exiting the game. Goodbye!")
			break

ORBIT_menu()
