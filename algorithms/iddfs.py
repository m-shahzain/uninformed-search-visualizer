class IDDFS:
    def __init__(self, grid, start, goal, max_depth=20):
        self.grid = [row[:] for row in grid]
        self.start = start
        self.goal = goal
        self.max_depth = max_depth

        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

        # Current iteration depth
        self.current_limit = 0
        
        # Stack for current depth iteration: (node, depth)
        self.frontier = [(start, 0)]
        self.frontier_set = {start}

        self.explored = set()
        self.explored_current_iteration = set()

        self.parent = {start: None}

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
        if self.found:
            return False

        # If current depth limit exhausted, increase limit and restart
        if not self.frontier:
            if self.current_limit >= self.max_depth:
                return False  # Reached max depth, stop

            # Start new iteration with increased depth
            self.current_limit += 1
            self.frontier = [(self.start, 0)]
            self.frontier_set = {self.start}
            self.explored_current_iteration = set()
            self.parent = {self.start: None}
            return True

        # Pop from stack (LIFO for DFS behavior)
        current, current_depth = self.frontier.pop()
        self.frontier_set.discard(current)

        # Skip if already explored in this iteration
        if current in self.explored_current_iteration:
            return True

        self.explored_current_iteration.add(current)
        self.explored.add(current)

        # Goal check
        if current == self.goal:
            self.found = True
            self.reconstruct_path()
            return False

        # Only expand if within current depth limit
        if current_depth < self.current_limit:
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

                # Skip if already explored in this iteration
                if neighbor in self.explored_current_iteration:
                    continue

                # Skip if already in frontier
                if neighbor in self.frontier_set:
                    continue

                new_depth = current_depth + 1
                self.parent[neighbor] = current

                self.frontier.append((neighbor, new_depth))
                self.frontier_set.add(neighbor)

                # Assign visit order when added to frontier (cumulative across iterations)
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