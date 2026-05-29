import webbrowser, threading, socket, sys, os
from app import app

def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def open_browser(port):
    webbrowser.open(f'http://localhost:{port}')

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else find_free_port()
    threading.Timer(1.5, open_browser, args=[port]).start()
    print(f"\n  >>> Salgateria rodando em http://localhost:{port} <<<\n")
    app.run(debug=False, host='0.0.0.0', port=port)
