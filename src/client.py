import socket

def send_http_request(path='/', method='GET', host='localhost', port=8000):
    """
    Send http request

    Args:
        path (str): URL path for HTTP request
        method (str): HTTP method to use
        host (str): Server hostname
        port (int): Server port number
    """
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.settimeout(5)

        client_socket.connect((host, port))
        print(f"Connected to {host}:{port}")

        http_request = (
            f"{method} {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"User-Agent: HTTP Client\r\n"
            f"Accept: text/html,application/json\r\n"
            f"\r\n"
        )

        print(f"Sending HTTP request:\n{http_request}")
        client_socket.send(http_request.encode('utf-8'))
        
        response = b""
        while True:
            chunk = client_socket.recv(4096)
            if not chunk:
                break
            response += chunk
        
        print("HTTP Response:")
        print(response.decode('utf-8'))

        
        client_socket.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    send_http_request()