import json
from heapq import heappop, heappush
from collections import defaultdict


def build_dependency_graph(tasks):
    task_map = {task["taskId"]: task for task in tasks}
    dependencies = defaultdict(list)
    in_degree = defaultdict(int)

    for task in tasks:
        if task["parentId"] is not None:
            dependencies[task["parentId"]].append(task["taskId"])
            in_degree[task["taskId"]] += 1
        else:
            in_degree[task["taskId"]] = 0

    return task_map, dependencies, in_degree


def topological_sort(tasks):
    _, dependencies, in_degree = build_dependency_graph(tasks)
    zero_in_degree = [task_id for task_id in in_degree if in_degree[task_id] == 0]
    order = []

    while zero_in_degree:
        current = zero_in_degree.pop(0)
        order.append(current)
        for neighbor in dependencies[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                zero_in_degree.append(neighbor)

    if len(order) == len(tasks):
        return order
    return None


def adjust_arrival_time_and_deadline(tasks, order):
    task_map = {task["taskId"]: task for task in tasks}

    for task_id in order:
        current_task = task_map[task_id]
        if current_task["parentId"] is not None:
            parent = task_map[current_task["parentId"]]
            current_task["adjustedArrival"] = max(current_task["releasedTime"],
                                                  parent.get("adjustedArrival", 0) + parent["executionTime"])
        else:
            current_task["adjustedArrival"] = current_task["releasedTime"]

    for task_id in reversed(order):
        current_task = task_map[task_id]
        if not any(task["parentId"] == task_id for task in tasks):
            current_task["adjustedDeadline"] = current_task["deadline"]
        else:
            children = [task_map[child_id] for child_id in order if task_map[child_id]["parentId"] == task_id]
            current_task["adjustedDeadline"] = min(current_task["deadline"],
                                                   min(child["adjustedDeadline"] - child["executionTime"] for child in
                                                       children))


def schedule_tasks(tasks):
    task_map = {task["taskId"]: task for task in tasks}
    remaining_time = {task["taskId"]: task["executionTime"] for task in tasks}
    execution_schedule = defaultdict(list)

    timeline = []
    for task in tasks:
        heappush(timeline, (task["adjustedArrival"], task["taskId"]))

    current_time = 0
    while timeline:
        available_tasks = []
        while timeline and timeline[0][0] <= current_time:
            arrival_time, task_id = heappop(timeline)
            task = task_map[task_id]
            heappush(available_tasks, (task["adjustedDeadline"], task_id))

        if not available_tasks:
            current_time = timeline[0][0] if timeline else current_time
            continue

        _, task_id = heappop(available_tasks)
        current_task = task_map[task_id]

        execution_start = current_time
        execution_end = current_time + remaining_time[task_id]
        execution_duration = remaining_time[task_id]
        remaining_time[task_id] = 0

        execution_schedule[task_id].append((execution_start, execution_end))
        current_time += execution_duration

        for task in tasks:
            if task["parentId"] == task_id:
                task["releasedTime"] = execution_end

        while available_tasks:
            _, task_id = heappop(available_tasks)
            task = task_map[task_id]
            heappush(timeline, (current_time, task_id))

    return execution_schedule


def format_output(tasks, execution_schedule):
    output = []
    for task in tasks:
        output.append({
            "taskId": task["taskId"],
            "releasedTime": task["adjustedArrival"],
            "deadline": task["adjustedDeadline"],
            "executionTimes": execution_schedule[task["taskId"]]
        })
    return output


with open("input.json", "r") as file:
    tasks = json.load(file)

order = topological_sort(tasks)
if not order:
    print("No valid execution order found.")

adjust_arrival_time_and_deadline(tasks, order)

execution_schedule = schedule_tasks(tasks)

output = format_output(tasks, execution_schedule)
with open("output.json", "w") as file:
    json.dump(output, file, indent=4)