# ============================================================
#  algorithms.py
#  All the calculations of the Operating Systems Simulator.
#  There is no GUI code in this file.
# ============================================================


# ============================================================
#  PART 1: CPU SCHEDULING
#
#  Each process is a dictionary, for example:
#      {'pid': 'P1', 'arrival': 0, 'burst': 5}
#
#  Each algorithm returns two things:
#      gantt   - list of (name, start, end) in the order they ran.
#                name is a process ID, or 'Idle' when the CPU has nothing to do.
#      results - one dictionary per process with its waiting and turnaround time.
# ============================================================

def calculate_times(processes, completion):
    # completion is a dictionary: {pid: time the process finished}
    #   Turnaround Time = Completion Time - Arrival Time
    #   Waiting Time    = Turnaround Time - Burst Time
    results = []
    for p in processes:
        turnaround = completion[p['pid']] - p['arrival']
        waiting = turnaround - p['burst']
        results.append({'pid': p['pid'], 'arrival': p['arrival'], 'burst': p['burst'],
                        'waiting': waiting, 'turnaround': turnaround})
    return results


def fcfs(processes):
    # Run the processes in order of arrival. Each one runs until it finishes.
    # (sorted keeps the input order when two processes arrive at the same time)
    order = sorted(processes, key=lambda p: p['arrival'])
    time = 0
    gantt = []
    completion = {}

    for p in order:
        if time < p['arrival']:
            # the CPU is idle until this process arrives
            gantt.append(('Idle', time, p['arrival']))
            time = p['arrival']
        gantt.append((p['pid'], time, time + p['burst']))
        time = time + p['burst']
        completion[p['pid']] = time

    return gantt, calculate_times(processes, completion)


def sjf_non_preemptive(processes):
    # When the CPU is free, pick the arrived process with the SHORTEST burst.
    # It runs until it finishes. Tie: earlier arrival, then the one entered first.
    time = 0
    gantt = []
    completion = {}

    while len(completion) < len(processes):
        # list the processes that have arrived and are not finished
        ready = []
        for p in processes:
            if p['arrival'] <= time and p['pid'] not in completion:
                ready.append(p)

        if len(ready) == 0:
            # nobody is ready: the CPU is idle until the next arrival
            next_arrival = None
            for p in processes:
                if p['pid'] not in completion:
                    if next_arrival is None or p['arrival'] < next_arrival:
                        next_arrival = p['arrival']
            gantt.append(('Idle', time, next_arrival))
            time = next_arrival
            continue

        shortest = ready[0]
        for p in ready:
            if p['burst'] < shortest['burst']:
                shortest = p
            elif p['burst'] == shortest['burst'] and p['arrival'] < shortest['arrival']:
                shortest = p

        gantt.append((shortest['pid'], time, time + shortest['burst']))
        time = time + shortest['burst']
        completion[shortest['pid']] = time

    return gantt, calculate_times(processes, completion)


def sjf_preemptive(processes):
    # Every time unit, run the arrived process with the SHORTEST REMAINING time.
    # A new process with less remaining time takes the CPU (preemption).
    # Tie: earlier arrival, then the one entered first. (So a newcomer with the
    # same remaining time does NOT interrupt the running process.)
    remaining = {}
    for p in processes:
        remaining[p['pid']] = p['burst']
    time = 0
    gantt = []
    completion = {}

    while len(completion) < len(processes):
        ready = []
        for p in processes:
            if p['arrival'] <= time and remaining[p['pid']] > 0:
                ready.append(p)

        if len(ready) == 0:
            name = 'Idle'
        else:
            shortest = ready[0]
            for p in ready:
                if remaining[p['pid']] < remaining[shortest['pid']]:
                    shortest = p
                elif (remaining[p['pid']] == remaining[shortest['pid']]
                      and p['arrival'] < shortest['arrival']):
                    shortest = p
            name = shortest['pid']
            remaining[name] = remaining[name] - 1
            if remaining[name] == 0:
                completion[name] = time + 1

        # add this time unit to the Gantt chart
        # (if the same process was running just before, make its block longer)
        if len(gantt) > 0 and gantt[-1][0] == name:
            gantt[-1] = (name, gantt[-1][1], time + 1)
        else:
            gantt.append((name, time, time + 1))
        time = time + 1

    return gantt, calculate_times(processes, completion)


def round_robin(processes, quantum):
    # Processes take turns from a queue. Each turn is at most 'quantum' units.
    # An unfinished process goes to the back of the queue.
    # Processes that arrive DURING a turn join the queue BEFORE the process
    # whose turn just ended.
    not_arrived = sorted(processes, key=lambda p: p['arrival'])
    queue = []
    remaining = {}
    for p in processes:
        remaining[p['pid']] = p['burst']
    time = 0
    gantt = []
    completion = {}

    while len(completion) < len(processes):
        # move every process that has arrived into the queue
        while len(not_arrived) > 0 and not_arrived[0]['arrival'] <= time:
            queue.append(not_arrived.pop(0))

        if len(queue) == 0:
            # queue is empty: the CPU is idle until the next arrival
            gantt.append(('Idle', time, not_arrived[0]['arrival']))
            time = not_arrived[0]['arrival']
            continue

        current = queue.pop(0)
        pid = current['pid']
        run_time = min(quantum, remaining[pid])
        gantt.append((pid, time, time + run_time))
        time = time + run_time
        remaining[pid] = remaining[pid] - run_time

        # processes that arrived during this turn join the queue first...
        while len(not_arrived) > 0 and not_arrived[0]['arrival'] <= time:
            queue.append(not_arrived.pop(0))

        # ...then the current process goes to the back (if it is not finished)
        if remaining[pid] > 0:
            queue.append(current)
        else:
            completion[pid] = time

    return gantt, calculate_times(processes, completion)


# ============================================================
#  PART 2: CONTIGUOUS MEMORY ALLOCATION
#
#  blocks    - list of block sizes, e.g. [100, 500, 200, 300, 600]
#              (block 0 is shown as B1, block 1 as B2, ...)
#  processes - list of dictionaries, e.g. {'pid': 'P1', 'size': 212}
#
#  Each block can hold only ONE process (fixed partitions).
#  Returns one dictionary per process: {'pid', 'size', 'block'}
#  where 'block' is the index of the block, or None if not allocated.
# ============================================================

def allocate_memory(blocks, processes, strategy):
    used = [False] * len(blocks)     # used[i] is True when block i holds a process
    results = []

    for p in processes:
        chosen = None
        for i in range(len(blocks)):
            # skip blocks that are already used or too small
            if used[i] or blocks[i] < p['size']:
                continue

            if strategy == 'First Fit':
                chosen = i          # the first block that fits
                break
            elif strategy == 'Best Fit':
                if chosen is None or blocks[i] < blocks[chosen]:
                    chosen = i      # the smallest block that fits
            elif strategy == 'Worst Fit':
                if chosen is None or blocks[i] > blocks[chosen]:
                    chosen = i      # the largest block that fits

        if chosen is not None:
            used[chosen] = True
        results.append({'pid': p['pid'], 'size': p['size'], 'block': chosen})

    return results


# ============================================================
#  PART 3: PAGE REPLACEMENT
#
#  pages      - the reference string as a list, e.g. [7, 0, 1, 2, 0, 3]
#  num_frames - number of frames in memory
#
#  Each algorithm returns two lists (one entry per page reference):
#      history - copy of the frames AFTER each reference (None = empty frame)
#      result  - 'F' for a page fault, 'H' for a hit
# ============================================================

def fifo(pages, num_frames):
    # Replace the page that was loaded EARLIEST.
    frames = [None] * num_frames
    load_order = []          # frame numbers in the order they were filled
    history = []
    result = []

    for page in pages:
        if page in frames:
            result.append('H')
        else:
            result.append('F')
            if None in frames:
                slot = frames.index(None)      # first empty frame
            else:
                slot = load_order.pop(0)       # frame with the oldest page
            frames[slot] = page
            load_order.append(slot)
        history.append(frames.copy())

    return history, result


def optimal(pages, num_frames):
    # Replace the page that will not be used for the LONGEST time in the future.
    frames = [None] * num_frames
    history = []
    result = []

    for i in range(len(pages)):
        page = pages[i]
        if page in frames:
            result.append('H')
        else:
            result.append('F')
            if None in frames:
                slot = frames.index(None)
            else:
                # find the page whose next use is furthest away
                slot = 0
                furthest = -1
                for f in range(num_frames):
                    next_use = len(pages)          # means "never used again"
                    for j in range(i + 1, len(pages)):
                        if pages[j] == frames[f]:
                            next_use = j
                            break
                    if next_use > furthest:        # ">" keeps the lowest frame on a tie
                        furthest = next_use
                        slot = f
            frames[slot] = page
        history.append(frames.copy())

    return history, result


def lru(pages, num_frames):
    # Replace the page that was USED least recently.
    frames = [None] * num_frames
    last_used = {}           # page -> position of its most recent use
    history = []
    result = []

    for i in range(len(pages)):
        page = pages[i]
        if page in frames:
            result.append('H')
        else:
            result.append('F')
            if None in frames:
                slot = frames.index(None)
            else:
                # find the page with the oldest last use
                slot = 0
                for f in range(num_frames):
                    if last_used[frames[f]] < last_used[frames[slot]]:
                        slot = f
            frames[slot] = page
        last_used[page] = i          # update on every reference (hits too)
        history.append(frames.copy())

    return history, result
