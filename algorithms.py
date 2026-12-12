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
    #Creates an empty list. Each process will get one result dictionary added to it,
    # and this list is what the function returns at the end.
    for p in processes:
        turnaround = completion[p['pid']] - p['arrival']
        #p['pid'] gets the process name, e.g. 'P1'.
        #completion[p['pid']] looks that name up in the completion dictionary to get the time the process finished
        #p['arrival'] is when the process arrived
        waiting = turnaround - p['burst']
        results.append({'pid': p['pid'], 'arrival': p['arrival'], 'burst': p['burst'],
                        'waiting': waiting, 'turnaround': turnaround})
    return results


def fcfs(processes):
    # Run the processes in order of arrival. Each one runs until it finishes.
    # (sorted keeps the input order when two processes arrive at the same time)
    order = sorted(processes, key=lambda p: p['arrival'])
    #Creates a new list of the same processes, sorted by arrival time (the original list is not changed).
    #sorted(...) does the sorting.
    #key=... tells it what to sort by.
    #lambda p: p['arrival'] means: "given a process p, return its arrival time."
    time = 0
    gantt = []
    completion = {}
    #An empty dictionary that will store {pid: finish time}. calculate_times() needs this at the end.
#Python's sort is stable, so if two processes arrive at the same time, they stay in the order the user entered 
# them. That is the FCFS tie-break.
    for p in order: #Goes through the processes one by one in arrival order.
        if time < p['arrival']: 
            # the CPU is idle until this process arrives
            gantt.append(('Idle', time, p['arrival'])) #Records an Idle block from the current time up to the arrival time
            time = p['arrival'] #Moves the clock forward to the moment the process arrives,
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

    while len(completion) < len(processes): #Keep looping until every process has finished.
        # list the processes that have arrived and are not finished
        ready = [] 
        for p in processes: #for every process
            if p['arrival'] <= time and p['pid'] not in completion:
                ready.append(p)
    #if process  has already arrived by the current time AND it has not finished yet.
    #Add it to the ready list. After this loop, ready holds every process that is waiting for the CPU.
        if len(ready) == 0:
            # nobody is ready: the CPU is idle until the next arrival
            next_arrival = None
            for p in processes:
                if p['pid'] not in completion: #Look only at unfinished processes
                    if next_arrival is None or p['arrival'] < next_arrival: #find-the-minimum
                        next_arrival = p['arrival'] #Store the new smallest arrival time.
            gantt.append(('Idle', time, next_arrival))
            time = next_arrival
            continue

        shortest = ready[0] #Assume the first ready process is the shortest, as a starting guess.
        for p in ready:
            if p['burst'] < shortest['burst']: #Found a strictly shorter burst, so shortest = p.
                shortest = p
            elif p['burst'] == shortest['burst'] and p['arrival'] < shortest['arrival']:
                shortest = p
        #Tie-break: same burst, so the one that arrived earlier wins. 
        #If arrival is also equal, neither condition triggers, so the existing shortest stays. 
        #Since ready follows input order, that means the one entered first wins.

        gantt.append((shortest['pid'], time, time + shortest['burst']))
        time = time + shortest['burst']
        completion[shortest['pid']] = time

    return gantt, calculate_times(processes, completion)

def sjf_preemptive(processes):
    # Every time unit, run the arrived process with the SHORTEST REMAINING time.
    # A new process with less remaining time takes the CPU (preemption).
    remaining = {} #An empty dictionary that will track how much CPU time each process still needs.
    for p in processes:
        remaining[p['pid']] = p['burst'] #Fills it so every process starts with remaining = its full burst
    time = 0
    gantt = []
    completion = {}

    while len(completion) < len(processes): #Keep going until every process has finished
        ready = [] #Fresh empty list every time unit.
        for p in processes:
            if p['arrival'] <= time and remaining[p['pid']] > 0:
                ready.append(p)
        #A process is ready if:
        # it has arrived 
        # it still has work left (remaining > 0).

        if len(ready) == 0: #Nobody is ready, so this time unit is Idle.
            name = 'Idle'
        else:
            shortest = ready[0] #Starting guess: the first ready process.
            for p in ready:
                if remaining[p['pid']] < remaining[shortest['pid']]: #if remaining is shoerter becomes the new shortest.
                    shortest = p
                elif remaining[p['pid']] == remaining[shortest['pid']] and p['arrival'] < shortest['arrival']:
                    shortest = p
    # Tie: earlier arrival, then the one entered first. (So a newcomer with the
    # same remaining time does NOT interrupt the running process.)
            name = shortest['pid'] #pull ou pid of the shortest process
            remaining[name] = remaining[name] - 1  #take one unit off this process's remaining time.
            if remaining[name] == 0: #If remaining is 0, the process just finished, so record when:
                completion[name] = time + 1 # the unit ends one tick after it started

        # add this time unit to the Gantt chart
        # (if the same process was running just before, make its block longer)
        if len(gantt) > 0 and gantt[-1][0] == name: #gantt[-1] is the last block, and [0] is its name.
        #basically checks if the prev time unit was used by the same process or idle
            gantt[-1] = (name, gantt[-1][1], time + 1) #extend the last block
        else:
            gantt.append((name, time, time + 1))#a different process --> add a new one-unit block 
        time = time + 1

    return gantt, calculate_times(processes, completion)


def round_robin(processes, quantum):
    # Processes take turns from a queue. Each turn is at most 'quantum' units.
    # An unfinished process goes to the back of the queue.
    # Processes that arrive DURING a turn join the queue BEFORE the process
    # whose turn just ended.
    not_arrived = sorted(processes, key=lambda p: p['arrival']) #all processes sorted by arrival time.
    queue = [] #The real ready queue: processes that have arrived and are waiting for the CPU.
    remaining = {} #Tracks how much time each process still needs
    for p in processes:
        remaining[p['pid']] = p['burst'] #start with remainint = to the full burst of each process 
    time = 0
    gantt = []
    completion = {}

    while len(completion) < len(processes): #epeat until every process has finished.
        while len(not_arrived) > 0 and not_arrived[0]['arrival'] <= time: 
            #if the not arrived /wiaitng is 
            #not empty & has the first p arrival time come?
            queue.append(not_arrived.pop(0))
        #eremoves the first p from the waiting & retur it then append puts it at the back of the queu

        if len(queue) == 0:
            # queue is empty: the CPU is idle until the next arrival
            gantt.append(('Idle', time, not_arrived[0]['arrival'])) #add idly time to the gantt fhart 
            time = not_arrived[0]['arrival']
            continue

        current = queue.pop(0) #Take the process at the front of the queue
        pid = current['pid']
        run_time = min(quantum, remaining[pid]) #It runs for the quantum, or less if it needs less to finish
        gantt.append((pid, time, time + run_time))
        time = time + run_time
        remaining[pid] = remaining[pid] - run_time #Subtract the time it used.

        # admit the processes that arrived during this turn join the queue first...
        while len(not_arrived) > 0 and not_arrived[0]['arrival'] <= time:
            queue.append(not_arrived.pop(0))

        # ...then the current process goes to the back (if it is not finished)
        if remaining[pid] > 0:
            queue.append(current)
        else:
            completion[pid] = time #Finished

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
    used = [False] * len(blocks)     # Creates a checklist with one False per block
    #When block i gets a process, used[i] becomes True, so it can't be given out again.
    results = [] #List of dictionaries : holds one result dictionary per process.

    for p in processes: #goes thru process in order given 
        chosen = None #None means "no block found yet" for this process
        #It will store the index of the selected block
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

        if chosen is not None: #If a block was found, mark it as used so later processes can't take it.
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

def fifo(pages, num_frames): #pages:the reference string
    #num_frames: how many frames memory has
    # Replace the page that was loaded EARLIEST. evict the page that has been in memory the longest
    #pg alr in  frame → hit (H), nothing to do.
    # pg not in  frame → page fault (F), it must be loaded. 
    # If all frames are full, one page must be evicted
    frames = [None] * num_frames #Creates the frames, all empty w the num of frames prpvideed
    load_order = []          # frame numbers in the order they were filled
    #The front of the list is always the slot holding the oldest page
    history = [] #list of the steps/snapshots
    result = []

    for page in pages: #Process the references one at a time, in order
        if page in frames: #If the page is already in one of the frames, it's a hit
            result.append('H')
        else:
            result.append('F') #if not  found → page fault.
            if None in frames: #ff there's an empty frame, use it
                slot = frames.index(None)      #no eviction needed.
            else: #All frames are full
                slot = load_order.pop(0)       # frame with the oldest page
            frames[slot] = page #put the new page into that slot
            load_order.append(slot) #add the slot to the back of load_order
        history.append(frames.copy()) #saves the frames after this reference.

    return history, result


def optimal(pages, num_frames):
    # Replace the page that will not be used for the LONGEST time in the future.
    frames = [None] * num_frames # frames start empty * num o framess there
    history = []
    result = []

    for i in range(len(pages)):# loops over the index i
        page = pages[i] #pg being requested right now
        if page in frames: #if alr in meem then hIT 
            result.append('H')
        else:
            result.append('F') #else pg fault 
            if None in frames:
                slot = frames.index(None) #if frame is empty, use the first empty one. NO EVICTION
            else:
                # find the page whose next use is furthest away
                slot = 0 #Starting guess for the victim frame.
                furthest = -1 #to find furthest next-use position found so far.
                #startign at -1 guarantees the first frame beats it.
                for f in range(num_frames): #Check each frame one by one 
                    next_use = len(pages)          # Assume this pg is nver used again 
                    #len(pages)counts the furthers possible process positons
                    for j in range(i + 1, len(pages)): #Scan the "future"
                        if pages[j] == frames[f]:
                            next_use = j
                            break
#If  pg in frame f appears again at position j, record that as its next use and break.
# only care about the first future use, so we stop searching.
                    if next_use > furthest:        # ">" keeps the lowest frame on a tie
                        furthest = next_use
                        slot = f
            frames[slot] = page #Put the new page into the chosen slot (o
        history.append(frames.copy()) #save a snapshot after every reference (hit or fa

    return history, result


def lru(pages, num_frames):
    # Replace the page that was USED least recently.
    frames = [None] * num_frames
    last_used = {}           # A dictionary mapping page → the position where it was most recently referenced.
    history = []
    result = []

    for i in range(len(pages)): #Loops by index, because we record the position i 
        page = pages[i]
        if page in frames: #Already in memory: hit.
            result.append('H')
        else:
            result.append('F') #page fault
            if None in frames: #if emptty  use the first one NO EVICTIONS
                slot = frames.index(None)
            else:
                # find the page with the oldest last use
                slot = 0 #assume the victime is frame 0
                for f in range(num_frames): #check every frame
                    if last_used[frames[f]] < last_used[frames[slot]]: #if the last used of curr fram is less than the frame of the slot make it the new slot in the frema
                        #find the minimum
                        slot = f #slot holds the frame whose page was used least recently.
            frames[slot] = page #Put the new page in the chosen slot.
        last_used[page] = i          # update on every reference (hits too)
        history.append(frames.copy())

    return history, result
