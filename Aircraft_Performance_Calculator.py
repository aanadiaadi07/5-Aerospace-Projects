# Step 1: Create calculation functions

def calculate_range(fuel_capacity, fuel_consumption_rate, true_air_speed):
    range = (fuel_capacity / fuel_consumption_rate) * true_air_speed
    return range


def calculate_endurance(fuel_capacity, fuel_consumption_rate):
    endurance = fuel_capacity / fuel_consumption_rate
    return endurance


def calculate_total_weight(empty_weight, payload, fuel_weight):
    total_weight = empty_weight + payload + fuel_weight
    return total_weight


def calculate_moment(weight, arm):
    moment = weight * arm
    return moment


def calculate_cg_position(moment_list, total_weight):
    total_moment = sum(moment_list)
    cg_position = total_moment / total_weight
    return cg_position


def calculate_lift(cl, rho, v, s):
    lift = 0.5 * cl * rho * v**2 * s
    return lift


def calculate_drag(cd, rho, v, s):
    drag = 0.5 * cd * rho * v**2 * s
    return drag


def calculate_weight(mass, g):
    weight = mass * g
    return weight


def calculate_acceleration(thrust, drag, weight, mass):
    acceleration = (thrust - drag - weight) / mass
    return acceleration


def calculate_velocity(initial_velocity, acceleration, time):
    velocity = initial_velocity + acceleration * time
    return velocity


def calculate_distance(velocity, time):
    distance = velocity * time
    return distance


# Step 2: Ask the user to enter aircraft information

print("====================================")
print("   AIRCRAFT PERFORMANCE CALCULATOR")
print("====================================")

print("\nEnter Aircraft Information")

fuel_capacity = float(input("Enter fuel capacity: "))
fuel_consumption_rate = float(input("Enter fuel consumption rate: "))
true_air_speed = float(input("Enter true air speed: "))

empty_weight = float(input("Enter operating empty weight: "))
payload = float(input("Enter payload weight: "))
fuel_weight = float(input("Enter fuel weight: "))


# Enter weight and arm information

print("\nCenter of Gravity Information")

number = int(input("How many weight and arm entries? "))

moment_list = []

for i in range(number):

    weight_value = float(input("Enter weight: "))
    arm_value = float(input("Enter arm: "))

    moment = calculate_moment(weight_value, arm_value)

    moment_list.append(moment)


# Enter aerodynamic information

print("\nAerodynamic Information")

cl = float(input("Enter lift coefficient (CL): "))
cd = float(input("Enter drag coefficient (CD): "))
rho = float(input("Enter air density: "))
v = float(input("Enter velocity: "))
s = float(input("Enter wing area: "))


# Enter aircraft motion information

print("\nAircraft Motion Information")

mass = float(input("Enter aircraft mass: "))
g = 9.81

thrust = float(input("Enter thrust: "))
drag_input = float(input("Enter drag for motion calculation: "))

initial_velocity = float(input("Enter initial velocity: "))
time = float(input("Enter time: "))


# Calculate aircraft performance

range = calculate_range(
    fuel_capacity,
    fuel_consumption_rate,
    true_air_speed
)

endurance = calculate_endurance(
    fuel_capacity,
    fuel_consumption_rate
)

total_weight = calculate_total_weight(
    empty_weight,
    payload,
    fuel_weight
)

cg_position = calculate_cg_position(
    moment_list,
    total_weight
)

lift = calculate_lift(cl, rho, v, s)

drag = calculate_drag(cd, rho, v, s)

weight = calculate_weight(mass, g)

acceleration = calculate_acceleration(
    thrust,
    drag_input,
    weight,
    mass
)

final_velocity = calculate_velocity(
    initial_velocity,
    acceleration,
    time
)

distance = calculate_distance(final_velocity, time)


# Step 3: Display the results

print("\n====================================")
print("       AIRCRAFT PERFORMANCE RESULTS")
print("====================================")

print("Range:", range)
print("Endurance:", endurance, "hours")
print("Total Weight:", total_weight)
print("Center of Gravity:", cg_position)
print("Lift:", lift)
print("Drag:", drag)
print("Weight:", weight)
print("Acceleration:", acceleration)
print("Final Velocity:", final_velocity)
print("Distance:", distance)

print("====================================")


# Step 4: Save results in a text file

file = open("aircraft_performance_analysis.txt", "w")

file.write("AIRCRAFT PERFORMANCE RESULTS\n")
file.write("-----------------------------\n")

file.write("Range: " + str(range) + "\n")
file.write("Endurance: " + str(endurance) + "\n")
file.write("Total Weight: " + str(total_weight) + "\n")
file.write("Center of Gravity: " + str(cg_position) + "\n")
file.write("Lift: " + str(lift) + "\n")
file.write("Drag: " + str(drag) + "\n")
file.write("Weight: " + str(weight) + "\n")
file.write("Acceleration: " + str(acceleration) + "\n")
file.write("Final Velocity: " + str(final_velocity) + "\n")
file.write("Distance: " + str(distance) + "\n")

file.close()

print("\nResults saved successfully!")