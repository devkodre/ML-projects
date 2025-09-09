import sys; args = sys.argv[1:]
import math
import re

def firstNumber(s):
    match = re.search(r'\d+', s)
    return int(match.group())

def findWidth(s, size):
    match = re.search(r'W(\d+)', s)
    if match: return int(match.group(1)) 
    else:
        sqrt_size = math.ceil(math.sqrt(size))
        return next(width for width in range(sqrt_size, size + 1) if size % width == 0)

def createGrid(size, width):
    height = size // width
    graph = {}

    for row in range(height):
        for col in range(width):
            node = row * width + col
            neighbors = []

            if row > 0:  
                neighbors.append((row - 1) * width + col)
            if row < height - 1:  # Has neighbor below
                neighbors.append((row + 1) * width + col)
            if col > 0:  # Has neighbor to the left
                neighbors.append(row * width + (col - 1))
            if col < width - 1:  # Has neighbor to the right
                neighbors.append(row * width + (col + 1))

            graph[node] = neighbors

    return graph

def display_grid(grid, width):
    height = len(grid) // width
    direction_map = {
        frozenset(['N', 'W', 'E', 'S']): '+',
        frozenset(['N', 'E', 'S']): '>',
        frozenset(['W', 'E', 'S']): 'v',
        frozenset(['N', 'W', 'S']): '<',
        frozenset(['N', 'W', 'E']): '^',
        frozenset(['N', 'W']): 'J',
        frozenset(['N', 'E']): 'L',
        frozenset(['W', 'S']): '7',
        frozenset(['E', 'S']): 'r',
        frozenset(['N']): 'N',
        frozenset(['W']): 'W',
        frozenset(['E']): 'E',
        frozenset(['S']): 'S',
        frozenset([]): '.',
    }

    def get_directions(node, neighbors):
        directions = []
        row, col = divmod(node, width)
        for neighbor in neighbors:
            n_row, n_col = divmod(neighbor, width)
            if n_row < row: directions.append('N')
            elif n_row > row: directions.append('S')
            if n_col < col: directions.append('W')
            elif n_col > col: directions.append('E')
        return frozenset(directions)

    for row in range(height):
        for col in range(width):
            node = row * width + col
            directions = get_directions(node, grid[node])
            print(direction_map.get(directions, ' '), end='')
        print()



def grfParse(lstArgs):
    graph = {'type': 'G', 'size': 0, 'width': 0, 'reward': 12, 'edges': [], 'vertices': {}}
    graph['size'] = firstNumber(lstArgs[0])
    graph['width'] = findWidth(lstArgs[0], graph['size'])

    grid = ''
    if ('G' in lstArgs[0][1:]): grid = createGrid(graph['size'], graph['width'])


    display_grid(grid, graph['width'])

    return graph

def grfSize(graph):
    return graph['size']

def grfNbrs(graph, v):
    return []

def grfGProps(graph):
    properties = {'width': graph['width'], 'rwd': graph['reward']}
    return properties

def grfVProps(graph, v):
    return 1

def grfEProps(graph, v1, v2):
    return 21

def grfStrEdges(lstArgs):
    return 3

def grfStrProps(graph):
    return True



def main():
    graph = grfParse(args)
    print(grfGProps(graph))

main()
#Siddhant, 7, 2024