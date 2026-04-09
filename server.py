#server.py

import http.server   
import json          
import os            
import urllib.parse  


#config
PORT = 8080                      #door num browsers connect to
SAVE_FILE = "game_save.json"     #saved game state stored
GAME_FILE = "index.html"         


#request handling class 
#class tells the server what to DO w/ different web requests
class GameHandler(http.server.BaseHTTPRequestHandler):
    #GET= browser asking for data (like loading a page)
    #POST= browser sending data to the server (like saving game state)

    def log_message(self, format, *args):
        #overrides default server log to make it friendlier.
        #* before args means it accepts any number of extra arguments.
        print(f"  [Server] {self.address_string()} - {format % args}")

    #get request
    def do_GET(self):
      path = urllib.parse.urlparse(self.path).path

      if path == '/':
        path = '/index.html'

      if path == '/load':
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                data = f.read()
            self._send_response(200, data, 'application/json')
        else:
            self._send_response(200, '{}', 'application/json')
        return

    #serve static files
      file_path = path.lstrip('/')

      if os.path.exists(file_path) and os.path.isfile(file_path):
        try:
            with open(file_path, 'rb') as f:
                content = f.read()

            if file_path.endswith('.html'):
                content_type = 'text/html'
            elif file_path.endswith('.css'):
                content_type = 'text/css'
            elif file_path.endswith('.js'):
                content_type = 'application/javascript'
            elif file_path.endswith('.json'):
                content_type = 'application/json'
            elif file_path.endswith('.png'):
                content_type = 'image/png'
            elif file_path.endswith('.jpg') or file_path.endswith('.jpeg'):
                content_type = 'image/jpeg'
            elif file_path.endswith('.gif'):
                content_type = 'image/gif'
            else:
                content_type = 'application/octet-stream'

            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(content)

        except Exception as e:
            error_msg = json.dumps({"error": str(e)})
            self._send_response(500, error_msg, 'application/json')
      else:
        self._send_response(404, '{"error": "Not found"}', 'application/json')

    #post request
    def do_POST(self):
        #called automatically when browser sends POST request
        #browser sends game state data as JSON in the request body, read that data and write it to file on disk
        if self.path == '/save':
            try:
                #read num of bytes data coming in
                #'Content-Length' browser sends header telling size
                content_length = int(self.headers.get('Content-Length', 0))

                #read num of bytes from request
                raw_body = self.rfile.read(content_length)

                #decode bytes into string, then parse JSON string into py dict 
                data = json.loads(raw_body.decode('utf-8'))

                #validate data has expected fields
                required_fields = ['boardState', 'currentPlayer', 'players']
                for field in required_fields:
                    if field not in data:
                        raise ValueError(f"Missing required field: {field}")

                #data back in readable JSON format
                #indent=2 makes the JSON human-readable (adds spaces/newlines)
                with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2)

                print(f"  [Server] Game saved! Board state has {len(data['boardState'])} cells.")
                self._send_response(200, '{"status": "saved"}', 'application/json')

            except (json.JSONDecodeError, ValueError) as e:
                error_msg = json.dumps({"error": str(e)})
                self._send_response(400, error_msg, 'application/json')

        else:
            self._send_response(404, '{"error": "Unknown endpoint"}', 'application/json')

    #helper method
    def _send_response(self, status_code, body, content_type):
        #sends HTTP response back to browser
        #parameters:
        #status_code: 200= ok, 400= bad request, 404= not found
        #body: content to send (a string)
        #content_type : tells the browser what type of data this is

        #encode string to bytes so http can read
        body_bytes = body.encode('utf-8')

        self.send_response(status_code)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', len(body_bytes))
        # CORS header: allows the browser to make requests from a file:// URL
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body_bytes)


#game state validation
def validate_game_state(state: dict) -> tuple[bool, str]:
    #check if loaded game state dictionary is valid before using it
    
    #parameters: state: Python dictionary (loaded from JSON)
    #returns: a tuple: (is_valid: bool, message: str)

    #check if boardState list of exactly 49 items
    if not isinstance(state.get('boardState'), list):
        return False, "boardState must be a list"
    if len(state['boardState']) != 49:
        return False, "boardState must have 49 cells"

    #check if each cell either None or an integer (player index)
    for i, cell in enumerate(state['boardState']):
        if cell is not None and not isinstance(cell, int):
            return False, f"Cell {i} must be null or an integer"

    #check if players list
    if not isinstance(state.get('players'), list):
        return False, "players must be a list"

    #check if currentPlayer valid index
    cp = state.get('currentPlayer')
    if not isinstance(cp, int) or cp < 0 or cp >= len(state['players']):
        return False, "currentPlayer is out of range"

    #check winCondition is 4 or 5
    wc = state.get('winCondition')
    if wc not in (4, 5):
        return False, "winCondition must be 4 or 5"

    return True, "OK"


#utility funcs
def check_win_python(board_state: list, player_idx: int, win_condition: int) -> list:
    #py ver of win-checking algorithm, mirrors JavaScript checkWin() function in index.html
    #for server-side verification (making sure the browser isn't cheating)
    #parameters: board_state: list of 49 values (None or player index), player_idx: player checking (0/1/2/3), win_condition: 4/5
    #returns: list of winning cell indices if a win is found, else empty list [].
    
    N = 7  #board size

    #directions: [row_delta, col_delta]
    directions = [
        (0, 1),   # horizontal →
        (1, 0),   # vertical ↓
        (1, 1),   # diagonal ↘
        (1, -1),  # diagonal ↙
    ]

    for row in range(N):
        for col in range(N):
            for dr, dc in directions:
                line = []  #collect indices of consecutive cells

                for step in range(win_condition):
                    r = row + dr * step
                    c = col + dc * step
                    #boundary check: must stay inside the 7×7 grid
                    if r < 0 or r >= N or c < 0 or c >= N:
                        break
                    idx = r * N + c  #convert 2D to 1D index
                    if board_state[idx] == player_idx:
                        line.append(idx)
                    else:
                        break  #streak broken

                if len(line) == win_condition:
                    return line  #return winning indices

    return []  # no win


def print_board(board_state: list, players: list) -> None:
    #prints the 7×7 board to the terminal in a human-readable format, useful for debugging
    N = 7
    player_initials = [p['name'][0].upper() for p in players]  #first letter of each name

    print("\n  Current Board State:")
    print("  " + "─" * 29)
    for row in range(N):
        row_str = "  | "
        for col in range(N):
            idx = row * N + col
            val = board_state[idx]
            if val is None:
                row_str += ".  "  # empty cell
            else:
                row_str += player_initials[val] + "  "  # player's initial
        print(row_str + "|")
    print("  " + "─" * 29)


#main entry
#block only runs when execute "python server.py" directly.
#does NOT run when this file is imported by another py file
print("before main")
if __name__ == '__main__':
    #check game HTML file exists in same directory
    if not os.path.exists(GAME_FILE):
        print(f"Warning: '{GAME_FILE}' not found in the current directory.")
        print(f"Make sure index.html is in the same folder as server.py.")

    #create server: listen on all network interfaces, on PORT 8080
    #'' as the host means "accept connections from any network interface"
    server = http.server.HTTPServer(('', PORT), GameHandler)

    print("=" * 50)
    print("  🗣️  Social Skills Game — Python Server")
    print("=" * 50)
    print(f"  Server running at: http://127.0.0.1:{PORT}")
    print(f"  Save file:         {SAVE_FILE}")
    print(f"  Press Ctrl+C to stop the server.")
    print("=" * 50)

    try:
        #serve_forever() runs an infinite loop, handling requests as they come in
        server.serve_forever()
    except KeyboardInterrupt:
        #ctrl+c pressed → shut down gracefully
        print("\n\n  Server stopped. Thanks for playing! 👋")
        server.shutdown()
