import subprocess
import sys

def run_file(filename):
    print("\n" + "=" * 60)
    print(f"Running {filename}")
    print("=" * 60)

    subprocess.run([sys.executable, filename])


while True:
    print("\nSMART TRAFFIC CONTROL USING GAME THEORY")
    print("=" * 60)
    print("1. Show Game Theory Model")
    print("2. Run Traffic Simulation")
    print("3. Show Performance Analysis")
    print("4. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        run_file("game_theory.py")

    elif choice == "2":
        run_file("traffic_simulation.py")

    elif choice == "3":
        run_file("analysis.py")

    elif choice == "4":
        print("Exiting program.")
        break

    else:
        print("Invalid choice. Please try again.")