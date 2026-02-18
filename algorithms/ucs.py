import heapq

class UCS:
    def __init__(self, grid, start, goal):
        self.grid = [row[:] for row in grid]
        self.start = start
        self.goal = goal

        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

        # Priority Queue: (cost, node)
        self.frontier = []
        heapq.heappush(self.frontier, (0, start))
        
        # Track which nodes are in frontier (for visualization)
        self.frontier_set = {start}

        self.explored = set()

        self.parent = {start: None}
        self.cost = {start: 0}

        self.visit_order = {start: 0}  # Start gets 0
        self.visit_counter = 0

        self.found = False
        self.path = []

        # Directions
        self.directions = [
            (-1, 0),     # up
            (0, 1),      # right
            (1, 0),      # down
            (1, 1),      # down-right
            (0, -1),     # left
            (-1, -1)     # up-left
        ]

    def step(self):
        if self.found or not self.frontier:
            return False

        # Get node with minimum cost
        current_cost, current = heapq.heappop(self.frontier)
        
        # Remove from frontier set
        self.frontier_set.discard(current)

        # Skip if already explored
        if current in self.explored:
            return True

        self.explored.add(current)

        # Goal check
        if current == self.goal:
            self.found = True
            self.reconstruct_path()
            return False

        for dx, dy in self.directions:
            new_row = current[0] + dx
            new_col = current[1] + dy

            neighbor = (new_row, new_col)

            # Bounds check
            if not (0 <= new_row < self.rows and 0 <= new_col < self.cols):
                continue

            # Wall check
            if self.grid[new_row][new_col] == -1:
                continue

            # Skip if already explored
            if neighbor in self.explored:
                continue

            # Movement cost (uniform cost of 1)
            step_cost = 1
            new_cost = current_cost + step_cost

            # If not visited OR found cheaper path
            if (neighbor not in self.cost or new_cost < self.cost[neighbor]):
                self.cost[neighbor] = new_cost
                self.parent[neighbor] = current

                heapq.heappush(self.frontier, (new_cost, neighbor))
                self.frontier_set.add(neighbor)

                # Assign visit order when added to frontier
                if neighbor not in self.visit_order:
                    self.visit_counter += 1
                    self.visit_order[neighbor] = self.visit_counter

        return True

    def reconstruct_path(self):
        current = self.goal
        self.path = []

        while current is not None:
            self.path.append(current)
            current = self.parent.get(current)

        self.path.reverse()

    def get_state(self):
        return {
            'frontier': list(self.frontier_set),
            'explored': list(self.explored),
            'path': self.path if self.found else [],
            'visit_order': self.visit_order,
            'found': self.found
        }