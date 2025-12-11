// Bingo Game Logic

class BingoGame {
    constructor() {
        this.grid = [];
        this.marked = [];
        this.gameWon = false;
        this.numbers = this.generateNumbers();
        this.init();
    }

    // Generate bingo numbers (1-75)
    generateNumbers() {
        const numbers = [];
        for (let i = 1; i <= 75; i++) {
            numbers.push(i);
        }
        return numbers.sort(() => Math.random() - 0.5);
    }

    // Initialize the game
    init() {
        this.grid = [];
        this.marked = [];
        this.gameWon = false;
        
        // Create 5x5 grid with random numbers
        for (let i = 0; i < 5; i++) {
            this.grid[i] = [];
            this.marked[i] = [];
            for (let j = 0; j < 5; j++) {
                // Center cell is FREE
                if (i === 2 && j === 2) {
                    this.grid[i][j] = 'FREE';
                    this.marked[i][j] = true; // Center is automatically marked
                } else {
                    this.grid[i][j] = this.numbers[i * 5 + j];
                    this.marked[i][j] = false;
                }
            }
        }
        
        this.renderBoard();
        this.updateStats();
    }

    // Render the bingo board
    renderBoard() {
        const bingoGrid = document.getElementById('bingoGrid');
        bingoGrid.innerHTML = '';
        
        for (let i = 0; i < 5; i++) {
            for (let j = 0; j < 5; j++) {
                const cell = document.createElement('div');
                cell.className = 'bingo-cell';
                
                const value = this.grid[i][j];
                cell.textContent = value === 'FREE' ? 'FREE' : value;
                
                // Add center class
                if (i === 2 && j === 2) {
                    cell.classList.add('center');
                }
                
                // Add marked class if marked
                if (this.marked[i][j]) {
                    cell.classList.add('marked');
                }
                
                // Add click event
                cell.addEventListener('click', () => this.toggleCell(i, j));
                
                bingoGrid.appendChild(cell);
            }
        }
    }

    // Toggle cell marking
    toggleCell(row, col) {
        // Don't allow unmarking the center FREE space
        if (row === 2 && col === 2) {
            return;
        }
        
        this.marked[row][col] = !this.marked[row][col];
        this.renderBoard();
        this.updateStats();
        
        // Check for winner
        if (this.checkBingo()) {
            this.winGame();
        }
    }

    // Check if there's a bingo (5 in a row)
    checkBingo() {
        // Check rows
        for (let i = 0; i < 5; i++) {
            if (this.marked[i].every(cell => cell)) {
                this.highlightWinningLine('row', i);
                return true;
            }
        }
        
        // Check columns
        for (let j = 0; j < 5; j++) {
            if (this.marked.every(row => row[j])) {
                this.highlightWinningLine('col', j);
                return true;
            }
        }
        
        // Check diagonal (top-left to bottom-right)
        if (this.marked.every((row, i) => row[i])) {
            this.highlightWinningLine('diag', 0);
            return true;
        }
        
        // Check diagonal (top-right to bottom-left)
        if (this.marked.every((row, i) => row[4 - i])) {
            this.highlightWinningLine('diag', 1);
            return true;
        }
        
        return false;
    }

    // Highlight winning line
    highlightWinningLine(type, index) {
        const cells = document.querySelectorAll('.bingo-cell');
        let cellsToHighlight = [];
        
        if (type === 'row') {
            for (let j = 0; j < 5; j++) {
                cellsToHighlight.push(index * 5 + j);
            }
        } else if (type === 'col') {
            for (let i = 0; i < 5; i++) {
                cellsToHighlight.push(i * 5 + index);
            }
        } else if (type === 'diag' && index === 0) {
            for (let i = 0; i < 5; i++) {
                cellsToHighlight.push(i * 5 + i);
            }
        } else if (type === 'diag' && index === 1) {
            for (let i = 0; i < 5; i++) {
                cellsToHighlight.push(i * 5 + (4 - i));
            }
        }
        
        cellsToHighlight.forEach(index => {
            cells[index].classList.add('winner');
        });
    }

    // Win the game
    winGame() {
        this.gameWon = true;
        document.getElementById('gameStatus').textContent = 'BINGO!';
        document.getElementById('gameStatus').style.color = '#FF6B6B';
        document.getElementById('winnerMessage').style.display = 'block';
        
        // Disable further clicks
        document.querySelectorAll('.bingo-cell').forEach(cell => {
            cell.style.pointerEvents = 'none';
        });
    }

    // Update game statistics
    updateStats() {
        let markedCount = 0;
        for (let i = 0; i < 5; i++) {
            for (let j = 0; j < 5; j++) {
                if (this.marked[i][j]) {
                    markedCount++;
                }
            }
        }
        
        document.getElementById('markedCount').textContent = markedCount;
        
        if (!this.gameWon) {
            document.getElementById('gameStatus').textContent = 'Playing...';
            document.getElementById('gameStatus').style.color = '#667eea';
        }
    }

    // Reset the game
    reset() {
        this.init();
        document.getElementById('winnerMessage').style.display = 'none';
        document.getElementById('gameStatus').textContent = 'Playing...';
        document.getElementById('gameStatus').style.color = '#667eea';
    }
}

// Global game instance
let game;

// Initialize when document is ready
document.addEventListener('DOMContentLoaded', () => {
    game = new BingoGame();
    
    // Button event listeners
    document.getElementById('newGameBtn').addEventListener('click', () => {
        game = new BingoGame();
        document.getElementById('winnerMessage').style.display = 'none';
        document.getElementById('gameStatus').textContent = 'Playing...';
        document.getElementById('gameStatus').style.color = '#667eea';
    });
    
    document.getElementById('resetBtn').addEventListener('click', () => {
        game.reset();
    });
    
    document.getElementById('backBtn').addEventListener('click', () => {
        window.location.href = '/home';
    });
});
