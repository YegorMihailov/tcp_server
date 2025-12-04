import select
import socket
from datetime import datetime

SERVER_ADDRESS = ('localhost', 8000)
MAX_CONNECTIONS = 10
INPUTS = []
OUTPUTS = []

def parse_http_request(data):
    try:
        request_text = data.decode('utf-8')

        lines = request_text.split('\r\n')
        if not lines:
            return None
        
        first_line = lines[0]

        parts = first_line.split()
        if len(parts) == 3:
            method, path, version = parts
            http_version = version.split('/')[1]
            
            headers = {}
            for line in lines[1:]:
                if not line:
                    break
                if ':' in line:
                    key, value = line.split(':', 1)
                    headers[key.strip()] = value.strip()
            
            body = ''
            if '\r\n\r\n' in request_text:
                body = request_text.split('\r\n\r\n', 1)[1]
            
            return {
                'method': method,
                'path': path,
                'http_version': http_version,
                'headers': headers,
                'body': body,
                'raw_request': request_text
            }
    except Exception as e:
        print(f"Error parsing HTTP request: {e}")
    
    return None

def create_http_response(status_code=200, content='', content_type='text/html'):
    status_messages = {
        200: 'OK',
        404: 'Not Found'
    }
    
    response_lines = [
        f"HTTP/1.1 {status_code} {status_messages.get(status_code, 'Unknown status code')}",
        f"Date: {datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT')}",
        f"Server: Python TCP HTTP Server",
        f"Content-Type: {content_type}; charset=utf-8",
        "",
        content
    ]
    
    return '\r\n'.join(response_lines)

def handle_http_request(request_data):
    parsed_request = parse_http_request(request_data)
    
    print(f"HTTP Request: {parsed_request['method']} {parsed_request['path']}")
    
    if parsed_request['path'] == '/':
        return create_http_response(
            content=f"""
            <html>
            <body>
                <h1>TCP Server</h1>
                <p>Request:</p>
                <pre>{parsed_request['raw_request']}</pre>
                <p>Time: {datetime.now()}</p>
            </body>
            </html>
            """
        )
    else:
        return create_http_response(
            status_code=404,
            content=f"""
            <html>
            <body>
                <h1>404 Not Found</h1>
                <p>The requested URL {parsed_request['path']} was not found on this server.</p>
            </body>
            </html>
            """
        )

def get_non_blocking_server_socket():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setblocking(0)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(SERVER_ADDRESS)
    server.listen(MAX_CONNECTIONS)

    return server

def handle_readables(readables, server):
    for resource in readables:
        if resource is server:
            connection, client_address = resource.accept()
            connection.setblocking(0)
            INPUTS.append(connection)
            print(f"New connection from {client_address}")
        else:
            try:
                data = resource.recv(4096)
                
                if data:
                    http_response = handle_http_request(data)
                    resource.send(http_response.encode('utf-8'))

            except Exception as e:
                print(f"Error handling request: {e}")

            clear_resource(resource)

def clear_resource(resource):
    if resource in OUTPUTS:
        OUTPUTS.remove(resource)
    if resource in INPUTS:
        INPUTS.remove(resource)
    
    resource.close()

if __name__ == '__main__':
    server_socket = get_non_blocking_server_socket()
    INPUTS.append(server_socket)
    
    print(f"Server is running on http://{SERVER_ADDRESS[0]}:{SERVER_ADDRESS[1]}")
    
    while INPUTS:
        readables, writables, exceptional = select.select(INPUTS, OUTPUTS, INPUTS)
        handle_readables(readables, server_socket)
    