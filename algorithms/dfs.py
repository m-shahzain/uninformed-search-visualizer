
class DFS: 
    def __init__(self, grid, start, goal): 
        self.grid = [row[:] for row in grid]
        self.start = start 
        self.goal = goal 
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0 

        self.frontier = [start]     # will work as stack 
        self.explored = set() 
        self.parent = {start: None}
        self.visit_order = {} 
        self.visit_counter = 0 
        self.found = False 
        self.path = []

        # Clockwise order including main diagonal
        self.directions = [
            (-1, 0),    # up 
            (0, 1),     # right 
            (1, 0),     # bottom
            (1, 1),     # bottom-right (diagonal)
            (0, -1),    # left
            (-1, -1)    # top-left (diagonal)
        ]

    def step(self): 
        if self.found or not self.frontier: 
            return False 

        current = self.frontier.pop() 

        if current in self.explored:
            return True

        self.explored.add(current)

        if current != self.start:
            self.visit_counter += 1
            self.visit_order[current] = self.visit_counter

        if current == self.goal: 
            self.found = True
            self.reconstruct_path() 
            return False 
 
        for dx, dy in reversed(self.directions): 
            new_row = current[0] + dx 
            new_col = current[1] + dy 
            neighbor = (new_row, new_col)

            if not (0 <= new_row < self.rows and 0 <= new_col < self.cols): 
                continue

            if self.grid[new_row][new_col] == -1:
                continue

            if neighbor in self.explored:
                continue

            if neighbor not in self.parent:
                self.parent[neighbor] = current
                self.frontier.append(neighbor)


        return True  

    def reconstruct_path(self): 
        current = self.goal 
        self.path = [] 

        while current is not None: 
            self.path.append(current) 
            current = self.parent.get(current)

    def get_state(self): 
        return {
            'frontier': list(self.frontier),
            'explored': list(self.explored),
            'path': self.path if self.found else [],
            'visit_order': self.visit_order,
            'found': self.found
        } 