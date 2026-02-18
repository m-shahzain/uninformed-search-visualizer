import tkinter as tk 

class MenuScreen: 

    def __init__(self):
        self.window = tk.Tk() 
        self.window.title("GOOD PERFORMACE TIME APP")
        self.window.geometry("500x400") 
        self.selected_algorithm = None 
        self.window.configure(bg='#2c3e50')  
        self.window.resizable(False, False)

    def draw(self):
        algorithms = [
            ("1. Breadth-First Search (BFS)", "BFS"),
            ("2. Depth First Search (DFS)", "DFS"),
            ("3. Uniform-Cost Search (UCS)", "UCS"),
            ("4. Depth-Limited Search (DLS)", "DLS"),
            ("5. Iterative Deepening DFS (IDDFS)", "IDDFS"),
            ("6. Bidirectional Search", "Bidirectional")
        ]

        for text, algo in algorithms: 
            button = tk.Button(self.window, 
                               text=text, font=("Arial", 14),
                               bg="#3498db", fg="white", activebackground="#2980b9", 
                               command =lambda a=algo: self.on_button_click(a))
            button.pack(pady=10)

    def on_button_click(self, algorithm): 
        self.selected_algorithm= algorithm
        print(f"Selected Algorithm: {self.selected_algorithm}")
        self.window.destroy() 

    @classmethod
    def getAlgorithmName(cls):
        instance = cls() 
        instance.draw() 
        instance.window.mainloop() 
        return instance.selected_algorithm 

if __name__ == "__main__":
    menu = MenuScreen()
    menu.draw() 
    menu.window.mainloop()