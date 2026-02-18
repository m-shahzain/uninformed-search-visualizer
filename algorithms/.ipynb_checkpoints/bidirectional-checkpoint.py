from collections import deque

class BidirectionalSearch:
    def __init__(self, grid, start, goal):
        self.grid = [row[:] for row in grid]
        self.start = start
        self.goal = goal

        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

        # Forward search (from start)
        self.frontier_forward = deque([start])
        self.frontier_forward_set = {start}
        self.explored_forward = set()
        self.parent_forward = {start: None}

        # Backward search (from goal)
        self.frontier_backward = deque([goal])
        self.frontier_backward_set = {goal}
        self.explored_backward = set()
        self.parent_backward = {goal: None}

        # Combined frontier and explored for visualization
        self.frontier_set = {start, goal}
        self.explored = set()

        self.visit_order = {start: 0, goal: 0}  # Both start and goal get 0
        self.visit_counter = 0

        self.found = False
        self.meeting_point = None
        self.path = []

        # Alternate between forward and backward search
        self.forward_turn = True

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

        if not self.frontier_forward and not self.frontier_backward:
            return False

        # Alternate between forward and backward search
        if self.forward_turn:
            if self.frontier_forward:
                self.step_forward()
        else:
            if self.frontier_backward:
                self.step_backward()

        self.forward_turn = not self.forward_turn

        # Update combined sets for visualization
        self.frontier_set = self.frontier_forward_set | self.frontier_backward_set
        self.explored = self.explored_forward | self.explored_backward

        return not self.found

    def step_forward(self):
        current = self.frontier_forward.popleft()
        self.frontier_forward_set.discard(current)

        if current in self.explored_forward:
            return

        self.explored_forward.add(current)

        # Check if we met the backward search
        if current in self.explored_backward or current in self.frontier_backward_set:
            self.found = True
            self.meeting_point = current
            self.reconstruct_path()
            return

        # Expand neighbors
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
            if neighbor in self.explored_forward:
                continue

            # Skip if already in frontier
            if neighbor in self.frontier_forward_set:
                continue

            self.parent_forward[neighbor] = current
            self.frontier_forward.append(neighbor)
            self.frontier_forward_set.add(neighbor)

            # Assign visit order when added to frontier
            if neighbor not in self.visit_order:
                self.visit_counter += 1
                self.visit_order[neighbor] = self.visit_counter

            # Check if we met the backward search
            if neighbor in self.explored_backward or neighbor in self.frontier_backward_set:
                self.found = True
                self.meeting_point = neighbor
                self.reconstruct_path()
                return

    def step_backward(self):
        current = self.frontier_backward.popleft()
        self.frontier_backward_set.discard(current)

        if current in self.explored_backward:
            return

        self.explored_backward.add(current)

        # Check if we met the forward search
        if current in self.explored_forward or current in self.frontier_forward_set:
            self.found = True
            self.meeting_point = current
            self.reconstruct_path()
            return

        # Expand neighbors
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
            if neighbor in self.explored_backward:
                continue

            # Skip if already in frontier
            if neighbor in self.frontier_backward_set:
                continue

            self.parent_backward[neighbor] = current
            self.frontier_backward.append(neighbor)
            self.frontier_backward_set.add(neighbor)

            # Assign visit order when added to frontier
            if neighbor not in self.visit_order:
                self.visit_counter += 1
                self.visit_order[neighbor] = self.visit_counter

            # Check if we met the forward search
            if neighbor in self.explored_forward or neighbor in self.frontier_forward_set:
                self.found = True
                self.meeting_point = neighbor
                self.reconstruct_path()
                return

    def reconstruct_path(self):
        self.path = []

        # Build path from start to meeting point
        current = self.meeting_point
        path_forward = []
        while current is not None:
            path_forward.append(current)
            current = self.parent_forward.get(current)
        path_forward.reverse()

        # Build path from meeting point to goal
        current = self.parent_backward.get(self.meeting_point)
        path_backward = []
        while current is not None:
            path_backward.append(current)
            current = self.parent_backward.get(current)

        # Combine paths
        self.path = path_forward + path_backward

    def get_state(self):
        return {
            'frontier': list(self.frontier_set),
            'explored': list(self.explored),
            'path': self.path if self.found else [],
            'visit_order': self.visit_order,
            'found': self.found
        }