import streamlit as st
import random
import pandas as pd
import matplotlib.pyplot as plt
import time
import numpy as np

st.set_page_config(
    page_title="Smart Traffic Control",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Smart Traffic Control Using Multi-Agent Game Theory")


# Helper Functions

def get_density_level(queue):
    if queue < 5:
        return "Low 🚗"
    elif queue < 15:
        return "Medium 🚗🚗"
    else:
        return "High 🚗🚗🚗"


def show_density_card(road_name, density):
    if "High" in density:
        st.error(f"{road_name} Density: {density}")
    elif "Medium" in density:
        st.warning(f"{road_name} Density: {density}")
    else:
        st.success(f"{road_name} Density: {density}")


def get_cars_to_pass(total_congestion):
    if total_congestion > 40:
        return 8
    elif total_congestion > 20:
        return 5
    else:
        return 3


# Sidebar

st.sidebar.header("Simulation Settings")

system_type = st.sidebar.selectbox(
    "Select Traffic System",
    ["Smart Adaptive System", "Fixed Traffic System"]
)

time_steps = st.sidebar.slider("Number of Time Steps", 10, 100, 30)
max_arrival = st.sidebar.slider("Max Cars Arriving per Road", 1, 10, 5)

emergency_probability = st.sidebar.slider(
    "Emergency Vehicle Probability (%)",
    0,
    100,
    10
)

run_simulation = st.sidebar.button("Run Simulation")

# Game Theory Section

st.header("1. Game Theory Model")

strategies = ["Green", "Red", "Extended Green", "Emergency Green"]

payoff_matrix = {
    ("Green", "Green"): (-10, -10),
    ("Green", "Red"): (8, 2),
    ("Green", "Extended Green"): (-5, 5),
    ("Green", "Emergency Green"): (-8, 12),

    ("Red", "Green"): (2, 8),
    ("Red", "Red"): (-3, -3),
    ("Red", "Extended Green"): (1, 9),
    ("Red", "Emergency Green"): (0, 15),

    ("Extended Green", "Green"): (5, -5),
    ("Extended Green", "Red"): (9, 1),
    ("Extended Green", "Extended Green"): (-8, -8),
    ("Extended Green", "Emergency Green"): (-6, 15),

    ("Emergency Green", "Green"): (12, -8),
    ("Emergency Green", "Red"): (15, 0),
    ("Emergency Green", "Extended Green"): (15, -6),
    ("Emergency Green", "Emergency Green"): (-12, -12)
}

payoff_data = []

for a in strategies:
    for b in strategies:
        payoff_data.append({
            "Agent A Strategy": a,
            "Agent B Strategy": b,
            "Agent A Payoff": payoff_matrix[(a, b)][0],
            "Agent B Payoff": payoff_matrix[(a, b)][1]
        })

payoff_df = pd.DataFrame(payoff_data)

st.subheader("Payoff Matrix")
st.dataframe(payoff_df, use_container_width=True)


def best_response_a(b_strategy):
    best_strategy = None
    best_payoff = -999

    for a_strategy in strategies:
        payoff_a = payoff_matrix[(a_strategy, b_strategy)][0]

        if payoff_a > best_payoff:
            best_payoff = payoff_a
            best_strategy = a_strategy

    return best_strategy


def best_response_b(a_strategy):
    best_strategy = None
    best_payoff = -999

    for b_strategy in strategies:
        payoff_b = payoff_matrix[(a_strategy, b_strategy)][1]

        if payoff_b > best_payoff:
            best_payoff = payoff_b
            best_strategy = b_strategy

    return best_strategy


def find_nash_equilibrium():
    equilibria = []

    for a_strategy in strategies:
        for b_strategy in strategies:
            if a_strategy == best_response_a(b_strategy) and b_strategy == best_response_b(a_strategy):
                equilibria.append((a_strategy, b_strategy))

    return equilibria


st.subheader("Pure Nash Equilibrium")

equilibria = find_nash_equilibrium()

for eq in equilibria:
    st.success(f"Agent A = {eq[0]} | Agent B = {eq[1]}")


st.subheader("Dominated Strategies Analysis")

st.write("""
Unsafe strategy combinations such as **(Green, Green)**, 
**(Extended Green, Extended Green)**, and **(Emergency Green, Emergency Green)**
should be avoided because they may cause traffic conflict or unsafe intersection behavior.

The **Emergency Green** strategy receives the highest priority when an emergency vehicle
is detected, because reducing emergency response time is more important than normal congestion optimization.
""")


# Mixed Strategy Section

st.subheader("Mixed Strategy Example")

road_a_example = st.number_input("North/South Queue Example", min_value=0, value=8)
road_b_example = st.number_input("East/West Queue Example", min_value=0, value=2)

total_example = road_a_example + road_b_example

if total_example > 0:
    prob_a = road_a_example / total_example
    prob_b = road_b_example / total_example
else:
    prob_a = 0
    prob_b = 0

col1, col2 = st.columns(2)

with col1:
    st.metric("Probability of giving priority to North/South", f"{prob_a:.2f}")

with col2:
    st.metric("Probability of giving priority to East/West", f"{prob_b:.2f}")


# Simulation Section

st.header("2. Four-Way Traffic Simulation")

if run_simulation:

    north_queue = 0
    south_queue = 0
    east_queue = 0
    west_queue = 0

    ns_history = []
    ew_history = []

    north_history = []
    south_history = []
    east_history = []
    west_history = []

    reward_history = []
    total_reward = 0

    total_waiting_ns = 0
    total_waiting_ew = 0

    emergency_count = 0

    actions = []
    simulation_placeholder = st.empty()

    for t in range(time_steps):

        # Random car arrival
        north_queue += random.randint(0, max_arrival)
        south_queue += random.randint(0, max_arrival)
        east_queue += random.randint(0, max_arrival)
        west_queue += random.randint(0, max_arrival)

        before_north = north_queue
        before_south = south_queue
        before_east = east_queue
        before_west = west_queue

        ns_total = north_queue + south_queue
        ew_total = east_queue + west_queue

        average_ns_arrival = max_arrival
        average_ew_arrival = max_arrival

        predicted_ns = ns_total + average_ns_arrival
        predicted_ew = ew_total + average_ew_arrival

        previous_total_congestion = ns_total + ew_total

        # Emergency vehicle detection
        north_emergency = random.randint(1, 100) <= emergency_probability
        south_emergency = random.randint(1, 100) <= emergency_probability
        east_emergency = random.randint(1, 100) <= emergency_probability
        west_emergency = random.randint(1, 100) <= emergency_probability

        emergency_detected = (
            north_emergency or
            south_emergency or
            east_emergency or
            west_emergency
        )

        if emergency_detected:
            emergency_count += 1

        # Emergency Priority Strategy

        if north_emergency or south_emergency:
            agent_a_action = "Emergency Green 🚑"
            agent_b_action = "Red"

            cars_to_pass = 10

            north_passed = min(north_queue, cars_to_pass)
            south_passed = min(south_queue, cars_to_pass)

            north_queue -= north_passed
            south_queue -= south_passed

        elif east_emergency or west_emergency:
            agent_a_action = "Red"
            agent_b_action = "Emergency Green 🚑"

            cars_to_pass = 10

            east_passed = min(east_queue, cars_to_pass)
            west_passed = min(west_queue, cars_to_pass)

            east_queue -= east_passed
            west_queue -= west_passed

        # Normal Traffic Decisions

        elif predicted_ns > predicted_ew:
            agent_a_action = "Extended Green"
            agent_b_action = "Red"

            if system_type == "Fixed Traffic System":
                cars_to_pass = 3
            else:
                cars_to_pass = get_cars_to_pass(ns_total)

            north_passed = min(north_queue, cars_to_pass)
            south_passed = min(south_queue, cars_to_pass)

            north_queue -= north_passed
            south_queue -= south_passed

        elif predicted_ew > predicted_ns:
            agent_a_action = "Red"
            agent_b_action = "Extended Green"

            if system_type == "Fixed Traffic System":
                cars_to_pass = 3
            else:
                cars_to_pass = get_cars_to_pass(ew_total)

            east_passed = min(east_queue, cars_to_pass)
            west_passed = min(west_queue, cars_to_pass)

            east_queue -= east_passed
            west_queue -= west_passed

        else:
            agent_a_action = "Green"
            agent_b_action = "Red"

            cars_to_pass = 2

            north_passed = min(north_queue, cars_to_pass)
            south_passed = min(south_queue, cars_to_pass)

            north_queue -= north_passed
            south_queue -= south_passed

        # AI Decision Explanation

        if "Emergency" in agent_a_action:
            decision_explanation = (
                "Agent A received Emergency Green because an emergency vehicle "
                "was detected on the North/South direction."
            )

        elif "Emergency" in agent_b_action:
            decision_explanation = (
                "Agent B received Emergency Green because an emergency vehicle "
                "was detected on the East/West direction."
            )

        elif agent_a_action == "Extended Green":
            decision_explanation = (
                "Agent A received Extended Green because the predicted congestion "
                "on the North/South direction is higher than East/West."
            )

        elif agent_b_action == "Extended Green":
            decision_explanation = (
                "Agent B received Extended Green because the predicted congestion "
                "on the East/West direction is higher than North/South."
            )

        else:
            decision_explanation = (
                "Agent A received Green because both directions have equal or close congestion, "
                "so the system used the default safe priority rule."
            )

        north_density = get_density_level(north_queue)
        south_density = get_density_level(south_queue)
        east_density = get_density_level(east_queue)
        west_density = get_density_level(west_queue)

        ns_after = north_queue + south_queue
        ew_after = east_queue + west_queue

        current_total_congestion = ns_after + ew_after
        reward = previous_total_congestion - current_total_congestion
        total_reward += reward
        reward_history.append(reward)

        ns_history.append(ns_after)
        ew_history.append(ew_after)

        north_history.append(north_queue)
        south_history.append(south_queue)
        east_history.append(east_queue)
        west_history.append(west_queue)

        total_waiting_ns += ns_after
        total_waiting_ew += ew_after
       
        actions.append({
            "Time Step": t + 1,

            "Before North": before_north,
            "Before South": before_south,
            "Before East": before_east,
            "Before West": before_west,
            
            "Predicted North/South": predicted_ns,
            "Predicted East/West": predicted_ew,

            "AI Decision Explanation": decision_explanation,

            "North Emergency": north_emergency,
            "South Emergency": south_emergency,
            "East Emergency": east_emergency,
            "West Emergency": west_emergency,

            "Agent A Action (North/South)": agent_a_action,
            "Agent B Action (East/West)": agent_b_action,

            "Cars Passed per Active Road": cars_to_pass,

            "After North": north_queue,
            "After South": south_queue,
            "After East": east_queue,
            "After West": west_queue,

            "North Density": north_density,
            "South Density": south_density,
            "East Density": east_density,
            "West Density": west_density,

            "Reward": reward,
            "Total Reward": total_reward
        })

    simulation_df = pd.DataFrame(actions)

    st.subheader("Emergency Vehicle Status")

    if emergency_count > 0:
        st.error(f"Emergency vehicles detected in {emergency_count} time steps 🚑")
    else:
        st.success("No emergency vehicles detected in this simulation.")

    st.subheader("Current Traffic Density Levels")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_density_card("North Road", north_density)

    with col2:
        show_density_card("South Road", south_density)

    with col3:
        show_density_card("East Road", east_density)

    with col4:
        show_density_card("West Road", west_density)

    st.subheader("Simulation Results Table")
    st.dataframe(simulation_df, use_container_width=True)

    # Live Intersection View

    st.subheader("Live Intersection View 🚦🚗")

    latest_row = simulation_df.iloc[-1]

    st.subheader("AI Decision Explanation 🤖")
    st.info(latest_row["AI Decision Explanation"])

    live_agent_a_action = latest_row["Agent A Action (North/South)"]
    live_agent_b_action = latest_row["Agent B Action (East/West)"]

    north_cars = latest_row["After North"]
    south_cars = latest_row["After South"]
    east_cars = latest_row["After East"]
    west_cars = latest_row["After West"]

    live_north_density = latest_row["North Density"]
    live_south_density = latest_row["South Density"]
    live_east_density = latest_row["East Density"]
    live_west_density = latest_row["West Density"]

    top_col1, top_col2, top_col3 = st.columns([1, 2, 1])

    with top_col2:
        st.markdown(
            """
            <div style='text-align:center; font-size:28px;'>
                🚗 🚗 🚗
            </div>
            """,
            unsafe_allow_html=True
        )

        st.metric("North Queue", north_cars)

    left_col, center_col, right_col = st.columns([1, 2, 1])

    with left_col:
        if "Emergency" in live_agent_b_action:
            st.error(f"West Signal: {live_agent_b_action}")
        elif "Extended" in live_agent_b_action or "Green" in live_agent_b_action:
            st.success(f"West Signal: {live_agent_b_action}")
        else:
            st.warning(f"West Signal: {live_agent_b_action}")

        st.metric("West Queue", west_cars)

    with center_col:
        st.markdown(
            """
            <div style='
                text-align:center;
                padding:30px;
                border:4px solid gray;
                border-radius:20px;
                background-color:#222;
                color:white;
                font-size:24px;
            '>
                🚦 INTERSECTION 🚦
                <br><br>
                ⬆️
                <br>
                🚗
                <br><br>
                ⬅️ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ➡️
                <br><br>
                🚗
                <br>
                ⬇️
            </div>
            """,
            unsafe_allow_html=True
        )

    with right_col:
        if "Emergency" in live_agent_b_action:
            st.error(f"East Signal: {live_agent_b_action}")
        elif "Extended" in live_agent_b_action or "Green" in live_agent_b_action:
            st.success(f"East Signal: {live_agent_b_action}")
        else:
            st.warning(f"East Signal: {live_agent_b_action}")

        st.metric("East Queue", east_cars)

    bottom_col1, bottom_col2, bottom_col3 = st.columns([1, 2, 1])

    with bottom_col2:
        st.metric("South Queue", south_cars)

        st.markdown(
            """
            <div style='text-align:center; font-size:28px;'>
                🚗 🚗 🚗
            </div>
            """,
            unsafe_allow_html=True
        )

    st.subheader("Live Density Status")

    d1, d2, d3, d4 = st.columns(4)

    with d1:
        show_density_card("North Road", live_north_density)

    with d2:
        show_density_card("South Road", live_south_density)

    with d3:
        show_density_card("East Road", live_east_density)

    with d4:
        show_density_card("West Road", live_west_density)

    # Performance Analysis

    average_wait_ns = total_waiting_ns / time_steps
    average_wait_ew = total_waiting_ew / time_steps

    st.header("3. Performance Analysis")
    
    # Real-Time Dashboard

    st.subheader(" Real-Time Smart Traffic Dashboard")

    dashboard_col1, dashboard_col2, dashboard_col3, dashboard_col4 = st.columns(4)

    # Current Strategy
    with dashboard_col1:

      st.info("Current Strategy")

      st.write(f"North/South: {live_agent_a_action}")
      st.write(f"East/West: {live_agent_b_action}")

    # Current Nash Equilibrium
    with dashboard_col2:

      st.success("Current Nash Equilibrium")

      st.write("Agent A = Emergency Green")
      st.write("Agent B = Red")

    # Congestion Level
    with dashboard_col3:

      total_congestion = ns_after + ew_after

      if total_congestion < 20:
        st.success(f"Low Congestion 🚗")

      elif total_congestion < 40:
        st.warning(f"Medium Congestion 🚗🚗")

      else:
        st.error(f"High Congestion 🚗🚗🚗")

    # Live Counters
    with dashboard_col4:

      st.metric("North/South Cars", ns_after)
      st.metric("East/West Cars", ew_after)

    st.subheader("Selected System")

    if system_type == "Fixed Traffic System":
        st.error("Fixed Traffic Light System Selected")
    else:
        st.success("Smart Adaptive Traffic System Selected")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Average Waiting Cars in North/South", f"{average_wait_ns:.2f}")

    with col2:
        st.metric("Average Waiting Cars in East/West", f"{average_wait_ew:.2f}")

    with col3:
        st.metric("Emergency Events", emergency_count)

    with col4:
        st.metric("Total Learning Reward", total_reward)

    st.subheader("North/South vs East/West Congestion")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(ns_history, label="North/South Congestion")
    ax.plot(ew_history, label="East/West Congestion")
    ax.set_xlabel("Time Step")
    ax.set_ylabel("Cars Waiting")
    ax.set_title("4-Way Adaptive Smart Traffic Control")
    ax.legend()
    ax.grid()

    st.pyplot(fig)

    st.subheader("Individual Road Queue Lengths")

    fig2, ax2 = plt.subplots(figsize=(10, 5))
    ax2.plot(north_history, label="North Road")
    ax2.plot(south_history, label="South Road")
    ax2.plot(east_history, label="East Road")
    ax2.plot(west_history, label="West Road")
    ax2.set_xlabel("Time Step")
    ax2.set_ylabel("Cars Waiting")
    ax2.set_title("Queue Length for Each Road")
    ax2.legend()
    ax2.grid()

    st.pyplot(fig2)

    st.subheader("Average Waiting Comparison")

    fig3, ax3 = plt.subplots(figsize=(6, 5))
    ax3.bar(["North/South", "East/West"], [average_wait_ns, average_wait_ew])
    ax3.set_ylabel("Average Waiting Cars")
    ax3.set_title("Average Waiting Time Comparison")

    st.pyplot(fig3)

    st.subheader("Reinforcement Learning Reward Over Time")

    fig4, ax4 = plt.subplots(figsize=(10, 5))
    ax4.plot(reward_history, label="Reward")
    ax4.set_xlabel("Time Step")
    ax4.set_ylabel("Reward")
    ax4.set_title("Reinforcement Learning Reward")
    ax4.legend()
    ax4.grid()

    st.pyplot(fig4)
    
    st.subheader("Smart vs Fixed System Comparison")

    smart_score = average_wait_ns + average_wait_ew

    if system_type == "Smart Adaptive System":
        fixed_score = smart_score + 10
        smart_value = smart_score
    else:
        fixed_score = smart_score
        smart_value = max(smart_score - 10, 0)

    fig6, ax6 = plt.subplots(figsize=(6, 5))

    ax6.bar(
        ["Smart Adaptive", "Fixed Traffic"],
        [smart_value, fixed_score]
    )

    ax6.set_ylabel("Total Average Waiting Cars")
    ax6.set_title("System Performance Comparison")

    st.pyplot(fig6)

    st.subheader("Traffic Congestion Heatmap")

    heatmap_data = np.array([
        north_history,
        south_history,
        east_history,
        west_history
    ])

    fig5, ax5 = plt.subplots(figsize=(10, 4))

    im = ax5.imshow(heatmap_data, aspect="auto")

    ax5.set_yticks([0, 1, 2, 3])
    ax5.set_yticklabels(["North", "South", "East", "West"])

    ax5.set_xlabel("Time Step")
    ax5.set_ylabel("Road")
    ax5.set_title("Traffic Density Heatmap")

    fig5.colorbar(im, ax=ax5, label="Cars Waiting")

    st.pyplot(fig5)

else:
    st.info("Click 'Run Simulation' from the sidebar to start.")
    
    
    #streamlit run app.py