import sys; args = sys.argv[1:]
import math
import random
import time
import re


def grfParse(s):
    #if not s or not s[0]: return {'rwd': 12, 'size':0, 'width': 5, 'height':0, 'nbrs': [], 'vertexMap':[] }
    graph = {'type':'G1','rwd': 12, 'size':0, 'width': 0, 'height':0, 'nbrs': [], 'vertexMap':[], 'bSquares': set(), 'bEdges': set(), 'jumps': set(), 'rewardEdges': {}}
    start = 1
    graph['size'] = int(s[0])
    if len(s)> 1 and s[1].isnumeric():
        graph['width'] = int(s[1])
        start = 2
    else:
        graph['width'] = findWidth(graph)
    
    graph['height'] = graph['size']//graph['width']
    graph['nbrs'], graph['vertexMap'] = initializeVertices(graph)


    for splice in s[start:]:
        if 'R' in splice or 'r' in splice:
            graph = parseR(graph, splice)

        elif 'B' in splice or 'b' in splice:
            graph = parseB(graph, splice)
        elif 'G' in splice:
            graph['type'] = splice
        #for debugging
        if debug:
            printGraph(graph,grfStrEdges(graph))
            print(splice)
            print()
        

    
    return graph

def parseB(graph, splice):
    s = splice[1:]
    width = graph['width']
    height = graph['height']
    vertexMap = graph['vertexMap']
    if any(c in splice for c in "NSEW"):
        direction = "".join([c for c in s if c in "NSEW"])
        edges = extractDirSlice(graph, s[:s.index(direction[0])],direction)
        for start, end in edges:
            if end in vertexMap[start]['nbrs']:
                vertexMap[start]['nbrs'].remove(end)
                vertexMap[end]['nbrs'].remove(start)
            else:
                vertexMap[start]['nbrs'].append(end)
                vertexMap[end]['nbrs'].append(start)
    else:
        vertex = int(s)
        neighbors = []
        i = vertex
        if i%width > 0: neighbors.append(i-1)
        if i%width < width-1: neighbors.append(i+1)
        if i//width > 0: neighbors.append(i-width)
        if i//width < height-1: neighbors.append(i+width)

        nbrs = [*neighbors]

        for nbr in nbrs:
            if nbr in vertexMap[vertex]['nbrs']:
                vertexMap[vertex]['nbrs'].remove(nbr)
                vertexMap[nbr]['nbrs'].remove(vertex)
            else:
                vertexMap[vertex]['nbrs'].append(nbr)
                vertexMap[nbr]['nbrs'].append(vertex)
    
    return graph
        


def parseR(graph, splice):
    s = splice[1:]
    secondNum = None
    if ":" in splice:

        if s[:s.find(":")].isnumeric():
            firstNum = int(s[:s.find(":")])
            secondNum = int(s[s.find(":")+1:])
            graph['vertexMap'][firstNum]['val'] = secondNum
        else:
            firstNum = int(s[1:])
            graph['rwd'] = firstNum
            
    else:
        firstNum = int(s)
        graph['vertexMap'][firstNum]['val'] = graph['rwd']
    
    return graph




def parseV(graph,splice):

    vertexMap = graph['vertexMap']
    height = graph['height']
    width = graph['width']
    size = graph['size']
    bSquares = graph['bSquares']

    gridCopy = [i for i in range(graph['size'])]
    if "R" not in splice and "B" not in splice:
        return graph
    directive = ""
    endIndex = 0
    #splices = splice.split(",")
    #for i in range(len(splice) - 1, -1, -1):
        #directive = splice[i] + directive
        #if splice[i].isalpha():
            #endIndex = i
            #break
    
    if 0< splice.find("R") and  0< splice.find("B"):
        endIndex = min(splice.find("R"),splice.find("B"))

    elif 0< splice.find("R"):
        endIndex = splice.find("R")
    else:
        endIndex = splice.find("B")
    directive = splice[endIndex:]
    
    splices = splice[1:endIndex].split(",")

    for i in range(len(splices)):
        if splices[i].isnumeric() or (splices[i][0] == '-' and splices[i][1:].isnumeric()):
            if int(splices[i]) < 0:
                splices[i] = size + int(splices[i])
                splices[i] = str(splices[i])
                 

    seen = set()
    for slice in splices:

        if slice.isnumeric() or (slice[0] == '-' and slice[1:].isnumeric()):
            if int(slice) not in seen:
                graph = assignVertex(graph, int(slice),directive)
                seen.add(int(slice))
        else:
            vSlice = extractSlice(slice)
            for vertex in gridCopy[vSlice]:
                if vertex not in seen:
                    graph = assignVertex(graph, vertex, directive)
                    seen.add(vertex)
    
    

    if "B" in directive:
        
        """for vertex in seen:

            neighbors = []
            i = vertex
            if i%width > 0: neighbors.append(i-1)
            if i%width < width-1: neighbors.append(i+1)
            if i//width > 0: neighbors.append(i-width)
            if i//width < height-1: neighbors.append(i+width)
            nbrs = [*neighbors]

            for nbr in nbrs:
                if nbr not in seen and nbr not in bSquares and vertex in vertexMap[nbr]['nbrs']:
                    vertexMap[nbr]['nbrs'].remove(vertex)
                    neighbors.remove(nbr)
                else:
                    if vertex not in vertexMap[nbr]['nbrs']:# and nbr in bSquares:
                        vertexMap[nbr]['nbrs'].append(vertex)
                        vertexMap[vertex]['nbrs'].append(nbr)
            vertexMap[vertex]['nbrs'] = [*({*vertexMap[vertex]['nbrs']}.intersection(bSquares))]
            for nbr in neighbors:
                if 0 <= nbr < size:# and nbr in bSquares:
                    vertexMap[vertex]['nbrs'].append(nbr)
                    vertexMap[nbr]['nbrs'].append(vertex)
            for vertex in vertexMap:   
                vertexMap[vertex]['nbrs'] = [*{*vertexMap[vertex]['nbrs']}]
        bSquares|=seen
    graph['vertexMap'] = vertexMap
    graph['bSquares'] = bSquares"""
        graph = toggleEdges(graph,seen, directive)
    
    return graph

def parseE(graph, splice):
    size = graph['size']
    if 0< splice.find("R"):
        endIndex = splice.find("R")
    else: endIndex = len(splice)

    if"@" in splice:
        vSplice = splice[splice.find("@")+1:endIndex]
        eType = "@"
    elif "+" in splice:
        vSplice = splice[splice.find("+")+1:endIndex]
        eType = "+"
    elif "~" == splice[1]:
        vSplice = splice[splice.find("~")+1:endIndex]
        eType = "~"
    elif "!" in splice:
        vSplice = splice[splice.find("!")+1:endIndex]
        eType = "!"
    elif "*" in splice:
        vSplice = splice[splice.find("*")+1:endIndex]
        eType = "*"
    else:
        vSplice = splice[1:endIndex]
        eType = "~"

    directive = splice[endIndex:]
    if any(c in vSplice for c in "NSEW"):
                direction = "".join([c for c in vSplice if c in "NSEW"])
                cType = vSplice[-1]
                edges = extractDirSlice(graph, vSplice[:vSplice.index(direction[0])],direction)
                seen = set()
                for vs,ve in edges:
                    if isinstance(vs,int) and isinstance(ve,int) and (vs,ve) not in seen:
                        graph = assignEdge(graph, vs,ve,eType,cType,directive)
                        seen.add((vs,ve))
    else:
        if "=" in vSplice:
            startSlices, endSlices = vSplice.split("=")[0],vSplice.split("=")[1]
            cType = "="
        if "~" in vSplice:
            startSlices, endSlices = vSplice.split("~")[0],vSplice.split("~")[1]
            cType = "~"    

        startSlices = startSlices.split(",") 
        endSlices = endSlices.split(",")
        gridCopy = [i for i in range(graph['size'])]

        startV = []
        endV = []

        for i in range(len(startSlices)):
            if startSlices[i].isnumeric() or (startSlices[i][0] == '-' and startSlices[i][1:].isnumeric()):
                if int(startSlices[i]) < 0:
                    v =  size + int(startSlices[i])
                    startV.append(str(v))
                else:
                    startV.append(str(startSlices[i]))
            else:
                for v in gridCopy[extractSlice(startSlices[i])]:
                    startV.append(str(v))
                


        for i in range(len(endSlices)):
            if endSlices[i].isnumeric() or (endSlices[i][0] == '-' and endSlices[i][1:].isnumeric()):
                if int(endSlices[i]) < 0:
                    v = size + int(endSlices[i])
                    endV.append(str(v))
                else:
                    endV.append(str(endSlices[i]))
            else:
                for v in gridCopy[extractSlice(endSlices[i])]:
                    endV.append(str(v))
        

        seen = set()
        for start,end in zip(startV,endV):
            if start.isnumeric() or (start[0] == '-' and start[1:].isnumeric()):
                if (int(start),int(end)) not in seen and (int(end),int(start)) not in seen:
                    graph = assignEdge(graph, int(start),int(end),eType,cType,directive)
                    seen.add((int(start),int(end)))
    return graph

def assignEdge(graph,start,end,eType,cType,directive):
    vertexMap = graph['vertexMap']
    if directive:
        if len(directive) > 1:
            rwd = int(directive[1:])
        else:
            rwd = graph['rwd']
    if eType == "~":
        if end in vertexMap[start]['nbrs']:
            vertexMap[start]['nbrs'].remove(end)
            if (start, end) in graph['rewardEdges']:
                del graph['rewardEdges'][(start, end)]
        else:
            vertexMap[start]['nbrs'].append(end)
            if directive:
                graph['rewardEdges'][(start, end)] = rwd
                

        if cType == "=" and start != end:
            if start in vertexMap[end]['nbrs']:
                vertexMap[end]['nbrs'].remove(start)
                if (end, start) in graph['rewardEdges']:
                    del graph['rewardEdges'][(end, start)]
            else:
                vertexMap[end]['nbrs'].append(start)
                if directive:
                    graph['rewardEdges'][(end, start)] = rwd

    elif eType == "+":
        if end not in vertexMap[start]['nbrs']:
            vertexMap[start]['nbrs'].append(end)
            if directive:
                graph['rewardEdges'][(start, end)] = rwd
        if cType == "="  and start != end:
            if start not in vertexMap[end]['nbrs']:
                vertexMap[end]['nbrs'].append(start)
                if directive:
                    graph['rewardEdges'][(end, start)] = rwd
    
    elif eType == "!":
        if end in vertexMap[start]['nbrs']:
            vertexMap[start]['nbrs'].remove(end)
            if (start, end) in graph['rewardEdges']:
                del graph['rewardEdges'][(start, end)]
        if cType == "="  and start != end:
            if start in vertexMap[end]['nbrs']:
                vertexMap[end]['nbrs'].remove(start)
                if (end, start) in graph['rewardEdges']:
                    del graph['rewardEdges'][(end, start)]
    
    elif eType == "*":
        if end not in vertexMap[start]['nbrs']:
            vertexMap[start]['nbrs'].append(end)
            if directive:
                graph['rewardEdges'][(start, end)] = rwd
        else:
            if directive:
                graph['rewardEdges'][(start, end)] = rwd

        if cType == "="  and start != end:
            if start not in vertexMap[end]['nbrs']:
                vertexMap[end]['nbrs'].append(start)
                if directive:
                    graph['rewardEdges'][(end, start)] = rwd
            else:
                if directive:
                    graph['rewardEdges'][(end, start)] = rwd
    elif eType == "@":
        if end in vertexMap[start]['nbrs']:
            if directive:
                graph['rewardEdges'][(start, end)] = rwd
        if cType == "="  and start != end:
            if start in vertexMap[end]['nbrs']:
                if directive:
                    graph['rewardEdges'][(end, start)] = rwd


    
    
    graph['vertexMap'] = vertexMap
    return graph

def extractDirSlice(graph, s,d):
    width = graph['width']
    size = graph['size']
    gridCopy = [i for i in range(graph['size'])]
    ogNbrs = [*graph['nbrs']]
    dNames = "NSEW"
    directions = [-width,width,1,-1]
    #sl = extractSlice(s)
    start = []
    end = []
    seen = set()
    splices = s.split(",")

    for i in range(len(splices)):
        if splices[i].isnumeric() or (splices[i][0] == '-' and splices[i][1:].isnumeric()):
            if int(splices[i]) < 0:
                splices[i] = size + int(splices[i])
                splices[i] = str(splices[i])
    for direction in d:
        for slice in splices:
            if slice.isnumeric() or (slice[0] == '-' and slice[1:].isnumeric()):
                if int(slice) not in seen:
                    vertex = int(slice)
                    if vertex + directions[dNames.find(direction)] in ogNbrs[vertex]:
                        start.append(vertex)
                        end.append(vertex + directions[dNames.find(direction)])
                    seen.add((vertex,direction))
            else:
                eSlice = extractSlice(slice)
                for vertex in gridCopy[eSlice]:
                    if vertex + directions[dNames.find(direction)] in ogNbrs[vertex]:
                        start.append(vertex)
                        end.append(vertex + directions[dNames.find(direction)])
                    seen.add((vertex,direction))
    return zip(start,end)
    

    """for dir in d:
        if sl:
            start = gridCopy[sl]
        else:
            start = gridCopy[int(s)]
        if isinstance(start,list):
            for vertex in start:
                if vertex + directions[dNames.find(dir)] in ogNbrs[vertex]:
                    end.append(vertex + directions[dNames.find(dir)])
            return zip(start,end)
        else:
            if start + directions[dNames.find(dir)] in ogNbrs[start]:
                end = start + directions[dNames.find(dir)]
            #return zip([start],[end])    
        
    return zip(start, end)"""


def toggleEdges(graph, vertexList, directive):
    #first 
    width = graph['width']
    height = graph['height']
    size = graph['size']
    vertexMap = graph['vertexMap']
    bEdges = graph['bEdges']
    

    for vertex in vertexList:
        neighbors = []
        i = vertex
        if i%width > 0: neighbors.append(i-1)
        if i%width < width-1: neighbors.append(i+1)
        if i//width > 0: neighbors.append(i-width)
        if i//width < height-1: neighbors.append(i+width)

        nbrs = [*neighbors]

        for nbr in [*vertexMap[vertex]['nbrs']]:
            if nbr not in nbrs and nbr not in vertexList:
                vertexMap[vertex]['nbrs'].remove(nbr)
                if vertex in vertexMap[nbr]['nbrs']:
                    vertexMap[nbr]['nbrs'].remove(vertex)
            
            if (vertex, nbr) in graph['rewardEdges'] and vertex != nbr and (not directive or nbr not in vertexList): 
                del graph['rewardEdges'][(vertex, nbr)]
            if (nbr, vertex) in graph['rewardEdges'] and vertex != nbr and (not directive or nbr not in vertexList):
                del graph['rewardEdges'][(nbr, vertex)]
        for v in vertexMap:
            if vertex in vertexMap[v]['nbrs'] and v not in vertexList and v not in nbrs:
                vertexMap[v]['nbrs'].remove(vertex)
            if (v, vertex) in graph['rewardEdges'] and vertex != v and (not directive or v not in vertexList):
                del graph['rewardEdges'][(v, vertex)]


        for nbr in nbrs:
            if nbr in vertexList: continue
            #if (vertex,nbr) in bEdges or (nbr,vertex) in bEdges:  
            if nbr in vertexMap[vertex]['nbrs']:
                vertexMap[vertex]['nbrs'].remove(nbr)
            else:
                vertexMap[vertex]['nbrs'].append(nbr)
            if vertex in vertexMap[nbr]['nbrs']:
                vertexMap[nbr]['nbrs'].remove(vertex)
            else:
                #vertexMap[vertex]['nbrs'].append(nbr)
                vertexMap[nbr]['nbrs'].append(vertex)
            #else:
                #vertexMap[vertex]['nbrs'].remove(nbr)
                #vertexMap[nbr]['nbrs'].remove(vertex) 
               #bEdges.add((vertex,nbr))
        
    graph['vertexMap'] =  vertexMap
    graph['bEdges'] = bEdges
    return graph



def assignVertex(graph,vertex,directive):
    vertexMap = graph['vertexMap']
    reward = graph['rwd']
    width = graph['width']
    if "R" in directive:
        if "B" in directive:
            d = directive.replace("B","")
        else:
            d = directive
        if len(d) > 1:
            if vertex in vertexMap:
                a = vertexMap[vertex]['val'] = int(d[1:])
            else:
                a = int(d[1:])
        else:
            if vertex in vertexMap:
                a = vertexMap[vertex]['val'] = reward
            else:
                a  = reward
        if vertex in vertexMap:
            vertexMap[vertex]['terminal'] = True

        #grid[vertex//width][vertex%width] = (a, True)
        graph['vertexMap'] = vertexMap
    
    return graph

def extractSlice(s):
    if s.count(":") == 1:
        if s[:s.find(":")] == "":
            a = None
        else:
            a = int(s[:s.find(":")])
        
        if s[s.find(":")+1:] == "":
            b = None
        else:
            b = int(s[s.find(":")+1:])
        return slice(a,b)
    elif s.count(":") == 2:
        if s[s.find(":")+1:s.find(":",s.find(":")+1)] == "":
            b = None
        else:
            b = int(s[s.find(":")+1:s.find(":",s.find(":")+1)])

        if s[:s.find(":")] == "":
            a = None
        else:
            a = int(s[:s.find(":")])
        
        if s[s.find(":",s.find(":")+1)+1:] == "":
            c = None
        else:
            c = int(s[s.find(":",s.find(":")+1)+1:])

        return slice(a, b, c)

def findSize(splice):
    if "G" in splice:
        size = ""
        if splice[1].isnumeric():
            i = 1
            while i < len(splice) and splice[i].isnumeric():
                size += splice[i]
                i+=1
            return int(size), 'G'
        elif splice[1] == "G":
            i = 2
            while i < len(splice) and splice[i].isnumeric():
                size += splice[i]
                i+=1
            return int(size), 'G'
        elif splice[1] == "N":
            i = 2
            while i < len(splice) and splice[i].isnumeric():
                size += splice[i]
                i+=1
            return int(size), 'N'

def findWidth(graph):
    n = graph['size']
    factors = []
    for factor in range(1, int(n ** 0.5) + 1):
        if n % factor == 0:
            factors.append(factor)
    return n//factors[-1]

def findReward(splice):
    if "R" in splice:
        r = ""
        i = splice.find("R") + 1
        while i < len(splice) and splice[i].isnumeric():
            r += splice[i]
            i+=1
        return int(r)
    return 12

def initializeVertices(graph):

    #vertex : [rwd value, Terminality (boolean), neighbors]
    width = graph['width']
    height = graph['height']
    size = graph['size']
    vertexMap = {}
    ogNbrs = []

    if graph['type'] == 'N' or graph['width'] == 0:
        for i in range(size):
            ogNbrs.append([])
            vertexMap[i] = {'val': None, 'terminal':False, 'nbrs':[]}
        return ogNbrs, vertexMap


    for i in range(height*width):
        x = []
        if i%width > 0: x.append(i-1)
        if i%width < width-1: x.append(i+1)
        if i//width > 0: x.append(i-width)
        if i//width < height-1: x.append(i+width)
        vertexMap[i] = {'val': None, 'terminal':False, 'nbrs': [*x] }
        ogNbrs.append(x)
    return ogNbrs, vertexMap

def getDirection(graph,vertex,neighbor):
    ogNbrs = graph['nbrs']
    width = graph['width']
    if width != 1:
        if neighbor-vertex == 1 and neighbor in ogNbrs[vertex]:
            return "R"
        if neighbor-vertex == -1 and neighbor in ogNbrs[vertex]:
            return "L"
    else:
        if neighbor-vertex == 1 and neighbor in ogNbrs[vertex]:
            return "D"
        if neighbor-vertex == -1 and neighbor in ogNbrs[vertex]:
            return "U"
    if neighbor-vertex == width and neighbor in ogNbrs[vertex]:
        return "D"
    if neighbor-vertex == -width and neighbor in ogNbrs[vertex]:
        return "U"
    graph['jumps'].add((vertex,neighbor))
    return "."
    
def getJumps(graph):
    jumps = graph['jumps']
    start=[]
    end = []
    start2 = ""
    end2 = ""
    start1 = ""
    end1 = ""
    seen = set()
    for i,jump in enumerate(jumps):
        if jump[1] == jump[0]:
            start1+=str(jump[0])
            end1+=str(jump[1])

            if i != len(jumps)-1:
                start1+=","
                end1+=","
            continue

        if (jump[1],jump[0]) in jumps:
            if (jump[1],jump[0]) in seen:
                continue
            start2+=str(jump[0])
            end2+=str(jump[1])
            seen.add(jump)

            if i != len(jumps)-1:
                start2+=","
                end2+=","
        else:
            start1+=str(jump[0])
            end1+=str(jump[1])

            if i != len(jumps)-1:
                start1+=","
                end1+=","
    start2 = start2.rstrip(",")
    start1 = start1.rstrip(",")
    end2 = end2.rstrip(",")
    end1 = end1.rstrip(",")

    
    if start2 and not start1:
        return "Jumps: " + start2 +'='+ end2
    if start1 and not start2:
        return "Jumps: " + start1 +'~'+ end1
    if start1 and start2:
        return "Jumps: " + start2 +'='+ end2 + ";" + start1 +'~'+ end1
    return ""

def printJumps(jumps):
    start2 = ""
    end2 = ""
    start1 = ""
    end1 = ""
    seen = set()
    for i,jump in enumerate(jumps):
        if jump[1] == jump[0]:
            start1+=str(jump[0])
            end1+=str(jump[1])

            if i != len(jumps)-1:
                start1+=","
                end1+=","
            continue

        if (jump[1],jump[0]) in jumps:
            if (jump[1],jump[0]) in seen:
                continue
            start2+=str(jump[0])
            end2+=str(jump[1])
            seen.add(jump)

            if i != len(jumps)-1:
                start2+=","
                end2+=","
        else:
            start1+=str(jump[0])
            end1+=str(jump[1])

            if i != len(jumps)-1:
                start1+=","
                end1+=","
    start2 = start2.rstrip(",")
    start1 = start1.rstrip(",")
    end2 = end2.rstrip(",")
    end1 = end1.rstrip(",")

    
    if start2 and not start1:
        print( start2 +'='+ end2)
    if start1 and not start2:
        print( start1 +'~'+ end1)
    if start1 and start2:
        print( start2 +'='+ end2 + ";" + start1 +'~'+ end1)


def getStrDirections(graph):
    allDirs = []
    g = ""
    for v in graph['vertexMap']:
        props = graph['vertexMap'][v]
        dirs = set()
        for nbr in props['nbrs']:
            dirs.add(getDirection(graph,v,nbr))
        allDirs.append(dirs)
    
    for s in allDirs:
        if not s and (graph['type'] != 'N' and graph['width'] != 0):
            g+= "."
            continue
        if s == "." or len(s) == 1:
            g+= str(*s)
            continue
        elif "." in s and len(s) > 1:
            s.remove(".")
            if s == "." or len(s) == 1:
                g+= str(*s)
                continue
        if len(s) == 2:
            if "." in s: s.remove(".")
            if "U" in s:
                if "R" in s:
                    g+=("V")
                elif "D" in s:
                    g+=("|")
                elif "L" in s:
                    g+=("M")
            elif "D" in s:
                if "R" in s:
                    g+=("S")
                elif "L" in s:
                    g+=("E")
            else:
                g+=("-")
        
        elif len(s) == 3:
            if "." in s: s.remove(".")
            if s == {"U","R","D"}:
                g+=("W")
            elif s == {"U","R","L"}:
                g+=("N")
            elif s == {"U","L","D"}:
                g+=("F")
            elif s == {"L","R","D"}:
                g+=("T")
        elif len(s) == 4:
            if "." in s: s.remove(".")
            g+=("+")
    return g

def getPolicy(graph, directions):
    g = ""
    for s in directions:
        if not s and (graph['type'] != 'N' and graph['width'] != 0):
            g+= "."
            continue
        if s == "." or len(s) == 1:
            g+= str(*s)
            continue
        elif "." in s and len(s) > 1:
            s.remove(".")
            if s == "." or len(s) == 1:
                g+= str(*s)
                continue
        if len(s) == 2:
            if "." in s: s.remove(".")
            if "U" in s:
                if "R" in s:
                    g+=("V")
                elif "D" in s:
                    g+=("|")
                elif "L" in s:
                    g+=("M")
            elif "D" in s:
                if "R" in s:
                    g+=("S")
                elif "L" in s:
                    g+=("E")
            else:
                g+=("-")
        
        elif len(s) == 3:
            if "." in s: s.remove(".")
            if s == {"U","R","D"}:
                g+=("W")
            elif s == {"U","R","L"}:
                g+=("N")
            elif s == {"U","L","D"}:
                g+=("F")
            elif s == {"L","R","D"}:
                g+=("T")
        elif len(s) == 4:
            if "." in s: s.remove(".")
            g+=("+")
    return g

def getNeighbors(graph, vertex):
    vertexMap = graph['vertexMap']
    nbrs = []
    for v in vertexMap:
        if vertex in vertexMap[v]['nbrs']:
            nbrs.append(v)
    return nbrs
        

def getVRewards(graph):
    g = ""
    for v in graph['vertexMap']:
        if graph['vertexMap'][v]['val'] != None:
            g+= f"{v}: rwd: {graph['vertexMap'][v]['val']}\n"
    return g

def getERewards(graph):
    g = ""
    for e in graph['rewardEdges']:
        g+= f"{e}: rwd: {graph['rewardEdges'][e]}\n"
    return g


def grfSize(graph):
    return graph['size']
def grfGProps(graph):
    if graph['type'] == 'N': 
        return {'rwd': graph['rwd']}
    return {'rwd': graph['rwd'], 'width': graph['width']}
def grfVProps(graph, v):
    if graph['vertexMap'][v]['val'] != None:
        return {'rwd': graph['vertexMap'][v]['val'], 'terminal':graph['vertexMap'][v]['terminal']}
    return {}
def grfNbrs(graph, v):
    #print(graph)
    return graph['vertexMap'][v]['nbrs']
def grfEProps(graph, v1, v2):
    if (v1, v2) in graph['rewardEdges']:
        return {'rwd': graph['rewardEdges'][(v1,v2)]}
    return {}
def grfStrEdges(graph):
    return getStrDirections(graph) + "\n" + getJumps(graph)

def printGraph(graph, g):
    if graph['type'] == 'N' or graph['width'] == 0:
        print('')
        return
    width = graph['width']
    size = graph['size']
    print("\n".join([g[x : x + width] for x in range(0,size,width)]))
    print(g[g.find("\n"):])

def printGrid(graph, g):
    if graph['type'] == 'N' or graph['width'] == 0:
        print('')
        return
    width = graph['width']
    size = graph['size']
    print("\n".join([g[x : x + width] for x in range(0,size,width)]))


    return 
def grfStrProps(graph):
    s =  str(grfGProps(graph))
    return s[1:len(s)-1].replace("'","") + "\n" + getVRewards(graph) + getERewards(graph)



def evaluateGrid(graph):

    if graph['type'] == 'G0':
        size = graph['size']
        seen = set()
        directions = [set() for i in range(size)]
        start = set()
        jumps = set()
        edgeFlag = False
        vertexProps = {}
        for edge in graph['rewardEdges']:
            start.add(edge)

        #maxReward = -99
        #for vertex in graph['vertexMap']:
            #if graph['vertexMap'][vertex]['val'] != None:
                #directions[vertex].add("*")
                #seen.add(vertex)
                #if graph['vertexMap'][vertex]['val'] > maxReward:
                    #maxReward = graph['vertexMap'][vertex]['val']


        for vertex in graph['vertexMap']:
            if graph['vertexMap'][vertex]['val'] != None:
                directions[vertex].add("*")
                seen.add(vertex)
                start.add((vertex, vertex, graph['vertexMap'][vertex]['val'], 0))
        queue = [start]

        for vertexGen in queue:
            if len(vertexGen) == 0: break
            q = set()
            for vertexProp in vertexGen:
                gen = []

                vertex = vertexProp[0]
                start = vertexProp[1]
                reward = vertexProp[2]
                step = vertexProp[3]

                if vertex not in graph['vertexMap']: continue
                for neighbor in getNeighbors(graph, vertex):
                    if (neighbor, start) in seen or neighbor in seen:
                        continue
                    gen.append((vertex,neighbor))
                    q.add((neighbor, start, reward,step+1))

                    if neighbor not in vertexProps:
                        vertexProps[neighbor] = set()
                    vertexProps[neighbor].add((reward, getDirection(graph,neighbor,vertex),step+1))

            
            queue.append(q)
            for vProp in q:
                seen.add((vProp[0],vProp[1]))
        
        for vertex in vertexProps:
            bestProps = []
            vPropLst = sorted([*vertexProps[vertex]], reverse = True)
            rwd = vPropLst[0][0]
            for vProp in vPropLst:
                if vProp[0] == rwd:
                    bestProps.append(vProp)

            bestProps.sort(key = lambda x: x[2])
            step = bestProps[0][2]
            for prop in bestProps:
                if prop[2] == step:
                    directions[vertex].add(prop[1])

        for i,dSet in enumerate(directions):
            if len(dSet) == 0:
                directions[i].add(".")

        print("Policy:")
        printGrid(graph,getPolicy(graph,directions))
        printJumps(jumps)
    else:
        size = graph['size']
        seen = set()
        directions = [set() for i in range(size)]
        start = set()
        jumps = set()
        vertexProps = {}
        edgeFlag = False
        for edge in graph['rewardEdges']:
            start.add(edge)
        
        #queue: (vertex, start, reward, step)
        #seen: (vertex, start)

        for vertex in graph['vertexMap']:
            if graph['vertexMap'][vertex]['val'] != None:
                directions[vertex].add("*")
                seen.add(vertex)
                start.add((vertex, vertex, graph['vertexMap'][vertex]['val'], 0))
        queue = [start]

        for vertexGen in queue:
            if len(vertexGen) == 0: break
            q = set()
            for vertexProp in vertexGen:
                gen = []

                vertex = vertexProp[0]
                start = vertexProp[1]
                reward = vertexProp[2]
                step = vertexProp[3]

                if vertex not in graph['vertexMap']: continue
                for neighbor in getNeighbors(graph, vertex):
                    if (neighbor, start) in seen or neighbor in seen:
                        continue
                    gen.append((vertex,neighbor))
                    q.add((neighbor, start, reward, step+1))

                    if neighbor not in vertexProps:
                        vertexProps[neighbor] = set()
                    vertexProps[neighbor].add((reward/(step+1), getDirection(graph,neighbor,vertex)))
            
            queue.append(q)
            for vProp in q:
                seen.add((vProp[0],vProp[1]))
        
        for vertex in vertexProps:
            vPropLst = sorted([*vertexProps[vertex]], reverse = True)
            rwd = vPropLst[0][0]
            directions[vertex].add(vPropLst[0][1])
            i = 1
            for vProp in vPropLst:
                if vProp[0] == rwd:
                    directions[vertex].add(vProp[1])
            
        



        for i,dSet in enumerate(directions):
            if len(dSet) == 0:
                directions[i].add(".")

        print("Policy:")
        printGrid(graph,getPolicy(graph,directions))
        printJumps(jumps)

        
        

#a = "1"
#a = "G10W5 E1:4S= E1E~ V3R6"
#args = a.split(" ")
debug = 0
def main():
    #if args == [''] or args == []: 
        #graph = {'rwd': 12, 'size':0, 'width': 5, 'height':0, 'nbrs': [], 'vertexMap':[] }
        #print(grfStrEdges(graph))
        #print(grfStrProps(graph))
    #else:
        graph = grfParse(args)
        #printGraph(graph,grfStrEdges(graph))
        #print(grfStrProps(graph))
        #print()
        evaluateGrid(graph)

        #printVRewards(graph)

        #print(grfNbrs(graph,1))
        #print(grfVProps(graph,0))


if __name__ == "__main__": main()
# Dev Kodre, Pd. 6, 2024
