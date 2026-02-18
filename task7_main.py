import menu 
import visualizer

if __name__ == "__main__":
    while True:
        algo = menu.MenuScreen.getAlgorithmName()
        if algo is None: 
            break

        vis = visualizer.Visualizer(algo)
        vis.run() 

