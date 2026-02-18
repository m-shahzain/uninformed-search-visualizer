import pygame
from algorithms.bfs import BFS
from algorithms.dfs import DFS
from algorithms.ucs import UCS 
from algorithms.dls import DLS
from algorithms.iddfs import IDDFS
from algorithms.bidirectional import BidirectionalSearch

# Constant values 
SCREEN_WIDTH = 800 
SCREEN_HEIGHT = 600 

UPPER_FRAME_HEIGHT_RATIO = 0.25

GRID_COLS = 10
GRID_ROWS = 8

# Cell states
EMPTY = 0
OBSTACLE = -1
START = 'S'
GOAL = 'T'


COLORS = {
    EMPTY: (255, 255, 255),
    OBSTACLE: (245, 15, 15),
    START: (0, 100, 0),
    GOAL: (2, 2, 122),
    "frontier": (255, 153, 0), 
    "explored": (0, 0, 255), 
    "path": (128, 0, 128)  
}

'''
A visualizer class which will show 2 frames 
- 1 is upper frame for instructions and pause/start buttong
- 2nd frame will be 10x8 grid 
'''
class Visualizer: 
    def __init__(self, algo): 
        self.algo_name = algo 

        self.grid = [[EMPTY for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        self.start = None
        self.goal = None
        self.is_running = False
        self.algorithm = None
        self.algo_state = None
        self.step_delay = 0
        self.max_step_delay = 10  # Delay between steps (frames)

        self.initialize_screen() 
    

    '''
    Following functions intialze the screen, its upper frame and grid part 
    '''
    def initialize_screen(self):
        pygame.init() 
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(f"{self.algo_name} Visualizer")
        self.clock = pygame.time.Clock()

        # size calculations 
        self.upper_frame_height = int(SCREEN_HEIGHT * UPPER_FRAME_HEIGHT_RATIO) 
        self.lower_frame_height = SCREEN_HEIGHT - self.upper_frame_height 

        self.upper_frame = pygame.Surface((SCREEN_WIDTH, self.upper_frame_height))
        self.lower_frame = pygame.Surface((SCREEN_WIDTH, self.lower_frame_height))

    def draw_upper_frame(self): 
        self.upper_frame.fill((227, 220, 220))      

        title_font = pygame.font.SysFont("Arial", 24, bold=True)
        info_font = pygame.font.SysFont("Arial", 16)

        self.upper_frame.blit(
            title_font.render("SEARCH ALGORITHM VISUALIZER", True, (0, 0, 0)),
            (10, 5),
        )

        self.upper_frame.blit(
            info_font.render(f"Algorithm: {get_full_name(self.algo_name)}", True, (0, 0, 0)),
            (10, 35),
        )

        instructions = [
            "Shift + Left click → Goal",
            "Ctrl + Left click → Start",
            "Plain left click → Obstacle",
            "Right click → Clear cell",
            "Frontier: Orange | Explored: Blue | Path: Purple",
        ]

        y = 60
        for text in instructions:
            self.upper_frame.blit(info_font.render(text, True, (0, 0, 0)), (10, y))
            y += 18

        # Draw Start/Pause button
        btn_rect = pygame.Rect(SCREEN_WIDTH - 160, 10, 140, 35)
        btn_color = (180, 220, 180) if not self.is_running else (220, 180, 180)
        btn_text = "Start" if not self.is_running else "Pause"
        
        pygame.draw.rect(self.upper_frame, btn_color, btn_rect)
        pygame.draw.rect(self.upper_frame, (0, 0, 0), btn_rect, 2)
        self.upper_frame.blit(
            info_font.render(btn_text, True, (0, 0, 0)),
            (btn_rect.x + 35, btn_rect.y + 10),
        ) 

        self.start_btn = btn_rect 

    def draw_grid(self):
        cell_w = SCREEN_WIDTH // GRID_COLS
        cell_h = self.lower_frame_height // GRID_ROWS 

        font = pygame.font.SysFont("Arial", 18, bold=True)

        for r in range(GRID_ROWS): 
            for c in range(GRID_COLS):
                x = c * cell_w 
                y = self.upper_frame_height + r * cell_h 
                value = self.grid[r][c]
                
                # Determine cell color based on algorithm state
                color = self.get_cell_color(r, c, value)
                
                pygame.draw.rect(
                    self.screen,
                    color,
                    (x, y, cell_w, cell_h)
                )
                
                # Draw cell border
                pygame.draw.rect(
                    self.screen,
                    (0, 0, 0),
                    (x, y, cell_w, cell_h),
                    2
                )

                # Draw text - show visit order or special markers
                pos = (r, c)
                text = ""
                text_color = (0, 0, 0)
                
                if value == OBSTACLE:
                    # Obstacles always show -1
                    text = "-1"
                    text_color = (255, 255, 255)
                    
                elif value == START:
                    # Start always shows "S" (never replaced)
                    text = "S"
                    text_color = (255, 255, 255)
                            
                elif value == GOAL:
                    # Goal ALWAYS shows "T" (never replaced with number)
                    text = "T"
                    text_color = (255, 255, 255)
                            
                else:
                    # Show visit order for explored/frontier cells, or 0 for empty
                    if self.algo_state and pos in self.algo_state['visit_order']:
                        text = str(self.algo_state['visit_order'][pos])
                        # White text on colored cells, black on white
                        if pos in self.algo_state['explored'] or pos in self.algo_state['frontier'] or pos in self.algo_state['path']:
                            text_color = (255, 255, 255)
                        else:
                            text_color = (0, 0, 0)
                    else:
                        # Empty cells show 0
                        text = "0"
                        text_color = (0, 0, 0)
                
                if text:
                    rendered = font.render(text, True, text_color)
                    text_rect = rendered.get_rect(center=(x + cell_w // 2, y + cell_h // 2))
                    self.screen.blit(rendered, text_rect)

    def get_cell_color(self, row, col, value):
        """Determine cell color based on algorithm state"""
        pos = (row, col)
        
        # Check algorithm state if running
        if self.algo_state:
            if pos in self.algo_state['path']:
                return COLORS["path"]
            elif pos in self.algo_state['explored']:
                return COLORS["explored"]
            elif pos in self.algo_state['frontier']:
                return COLORS["frontier"]
        
        # Default colors
        if value == START:
            return COLORS[START]
        elif value == GOAL:
            return COLORS[GOAL]
        elif value == OBSTACLE:
            return COLORS[OBSTACLE]
        else:
            return COLORS[EMPTY]

    '''
    Mouse event handler to place -1, S, T  in grid cell 
    '''
    def check_mouse_event(self, event): 
        mouse_x, mouse_y = event.pos 

        if self.start_btn.collidepoint(mouse_x, mouse_y):
            if not self.is_running and self.start and self.goal:
                # Initialize algorithm when starting
                self.initialize_algorithm()
            self.is_running = not self.is_running
            return
        
        if mouse_y > self.upper_frame_height:
            row, col = self.get_grid_pos(mouse_x, mouse_y)
            keys = pygame.key.get_mods()

            if event.button == 1:  # Left click
                if keys & pygame.KMOD_SHIFT:  # Shift + Left click → Goal
                    if self.goal:
                        old_r, old_c = self.goal
                        self.grid[old_r][old_c] = EMPTY
                    self.goal = (row, col)
                    self.grid[row][col] = GOAL
                elif keys & pygame.KMOD_CTRL:  # Ctrl + Left click → Start
                    if self.start:
                        old_r, old_c = self.start
                        self.grid[old_r][old_c] = EMPTY
                    self.start = (row, col)
                    self.grid[row][col] = START
                else:  # Plain left click → Obstacle
                    if (row, col) != self.start and (row, col) != self.goal:
                        self.grid[row][col] = OBSTACLE
            elif event.button == 3:  # Right click → Clear cell
                if (row, col) == self.start:
                    self.start = None
                elif (row, col) == self.goal:
                    self.goal = None
                self.grid[row][col] = EMPTY

    def get_grid_pos(self, x, y):
        cell_w = SCREEN_WIDTH // GRID_COLS
        cell_h = self.lower_frame_height  // GRID_ROWS
        row = (y - self.upper_frame_height) // cell_h
        col = x // cell_w
        return row, col
    
    def initialize_algorithm(self):
        algorithm = {
            "bfs": BFS, 
            "dfs": DFS, 
            "ucs": UCS,
            "dls": DLS,
            "iddfs": IDDFS,
            "bidirectional": BidirectionalSearch
        }
        algo_class = algorithm.get(self.algo_name.lower())

        if algo_class is None:
            print(f"Algorithm '{self.algo_name}' not found!")
            return

        self.algorithm = algo_class(self.grid, self.start, self.goal)
        self.algo_state = self.algorithm.get_state()
    
    '''
    Main Loop
    '''
    def run_loop(self): 
        running = True

        while running:
            self.clock.tick(60)       
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.check_mouse_event(event)
                
            if self.is_running and self.start and self.goal and self.algorithm:
                self.step_algorithm()

             # Draw frames
            self.draw_upper_frame()
            self.screen.blit(self.upper_frame, (0, 0))

            self.lower_frame.fill((197, 197, 240))
            self.screen.blit(self.lower_frame, (0, self.upper_frame_height))

            self.draw_grid()
            pygame.display.flip()

        pygame.quit()

    '''
    function to simulate the algorithm step by step   
    '''
    def step_algorithm(self): 
        # Add delay between steps for visualization
        self.step_delay += 1
        if self.step_delay < self.max_step_delay:
            return
        
        self.step_delay = 0
        
        # Execute one step of the algorithm
        continue_search = self.algorithm.step()
        self.algo_state = self.algorithm.get_state()
        
        # Stop if algorithm is complete
        if not continue_search:
            self.is_running = False

    '''
    Run method to call main loop function 
    '''
    def run(self): 
        self.run_loop() 


'''
Helper funciton to get full name of algorithm 
'''
def get_full_name(algo): 
    names = {
        "bfs": "Breadth-First Search (BFS)",
        "dfs": "Depth-First Search (DFS)",
        "ucs": "Uniform-Cost Search (UCS)",
        "dls": "Depth-Limited Search (DLS)",
        "iddfs": "Iterative Deepening DFS (IDDFS)",
        "bidirectional": "Bidirectional Search"
    }
    return names.get(algo.lower(), "Unknown Algorithm")

if __name__ == "__main__":
    vis = Visualizer("bfs")
    vis.run_loop()