grid_room2 = [[0 for _ in range(3)] for _ in range(3)]
grid_room2[0][1] = -3 

grid_room2[2][2] = 3

def dfs(row, col, grid):
    if grid[row][col] == -2:
        return True
    
    adj = get_adjacent(row, col, grid)
        
    grid[row][col] = 1
    
    print("row:" + str(row) + ' ' +"col:" + str(col)+ ' ' + 'grid'+ str(grid[row][col]) + '\n')
    
    #print(len(adj))
    
    for i in range(len(adj)):
        newRow = adj[i][0]
        newCol = adj[i][1]
        
        #print("new row:" + str(newRow) + ' ' + "new col:" + str(newCol)+ ' ' + 'grid'+ str(grid[newRow][newCol])  + '\n')
    
        if grid[newRow][newCol] == -1 or grid[newRow][newCol] == 1:
            continue
        
        if grid[newRow][newCol] == 3:
            return True
        

        
        
        
        if dfs(newRow, newCol, grid) and (row != 0 or col != 1):
            print("returning to", row, col)
            return True
        
        
    return False

def get_adjacent(row, col, grid):
    global state
    adj = []


    dRow = [0, 1, 0, -1]
    dCol = [1, 0, -1, 0]
    
    for i in range(len(dRow)):
        newRow = row + dRow[i]
        newCol = col + dCol[i]
        
        if cell_exists(newRow, newCol, grid) and grid[newRow][newCol] != -1 and grid[newRow][newCol] != 1:
            validAdj = []
            validAdj.append(newRow)
            validAdj.append(newCol)
            adj.append(validAdj)
        
    return adj
        

def cell_exists(row, col, grid):
    return row >= 0 and row < len(grid) and col >= 0 and col < len(grid[0])

dfs(0, 1, grid_room2)