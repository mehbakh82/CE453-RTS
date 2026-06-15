import json
import math
from math import gcd
from functools import reduce


def is_schedulable(tasks, key):
    tasks = sorted(tasks, key=lambda x: x[key])
    utilization = sum(task["executionTime"] / task[key] for task in tasks)
    n = len(tasks)
    bound = n * (2 ** (1 / n) - 1)

    if utilization <= bound:
        return True
    elif bound < utilization <= 1:
        return None
    else:
        return False


def lcm(a, b):
    return a * b // gcd(a, b)


def lcm_multiple(numbers):
    return reduce(lcm, numbers)


def simulate_rm(tasks):
    tasks = sorted(tasks, key=lambda x: x["period"])
    hyperperiod = lcm_multiple([task["period"] for task in tasks])

    timeline = [None] * hyperperiod
    remaining_time = {task["taskId"]: 0 for task in tasks}
    arrivals = {task["taskId"]: 0 for task in tasks}

    for t in range(hyperperiod):
        for task in tasks:
            if t == arrivals[task["taskId"]]:
                arrivals[task["taskId"]] += task["period"]
                remaining_time[task["taskId"]] = task["executionTime"]

        highest_priority_task = None
        for task in tasks:
            if remaining_time[task["taskId"]] > 0 and t < arrivals[task["taskId"]]:
                if highest_priority_task is None or task["period"] < highest_priority_task["period"]:
                    highest_priority_task = task

        if highest_priority_task:
            timeline[t] = highest_priority_task["taskId"]
            remaining_time[highest_priority_task["taskId"]] -= 1

            if remaining_time[highest_priority_task["taskId"]] > 0 and t + 1 == arrivals[highest_priority_task["taskId"]]:
                return False

    return True


def response_time_analysis(tasks):
    tasks = sorted(tasks, key=lambda x: x["deadline"])

    for i, task in enumerate(tasks):
        Ri_prev = sum(tasks[j]["executionTime"] for j in range(i + 1))

        while True:
            interference = 0
            for j in range(i):
                interference += math.ceil(Ri_prev / tasks[j]["period"]) * tasks[j]["executionTime"]

            Ri = task["executionTime"] + interference

            if Ri == Ri_prev:
                break

            if Ri > task["deadline"]:
                return False

            Ri_prev = Ri

        if Ri > task["deadline"]:
            return False

    return True


def read_input(file_path):
    with open(file_path, "r") as f:
        return json.load(f)


def write_output(result, file_path):
    with open(file_path, "w") as f:
        json.dump(result, f, indent=2)


tasks = read_input("input.json")

rm_schedulable_utilization_test = is_schedulable(tasks, "period")
rm_schedulable_hyperperiod_simulation_test = simulate_rm(tasks)
dm_schedulable_utilization_test = is_schedulable(tasks, "deadline")
dm_schedulable_response_time_analysis_test = response_time_analysis(tasks)

result = {
    "rm (utilization test)": rm_schedulable_utilization_test,
    "rm (hyperperiod simulation)": rm_schedulable_hyperperiod_simulation_test,
    "dm (utilization test)": dm_schedulable_utilization_test,
    "dm (response time analysis test)": dm_schedulable_response_time_analysis_test
}

write_output(result, "output.json")
