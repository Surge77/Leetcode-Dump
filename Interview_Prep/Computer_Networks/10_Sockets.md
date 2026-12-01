# Sockets and Network Programming

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A **socket** is the operating system's endpoint for network communication: a program reads and writes it like a file
descriptor. A TCP **server** calls `socket()`, `bind()` to an address and port, `listen()` to accept connection
requests, and `accept()` to get a **new socket per client**; a **client** calls `socket()` and `connect()`. Then both
`send()` and `recv()`. A TCP connection is identified by the **4-tuple** (source IP, source port, destination IP,
destination port), which is why one listening port serves thousands of clients. TCP is a byte stream, so applications
must **frame** messages (length prefix or delimiter). To serve many clients, use threads, or **non-blocking I/O with
an event loop** (`select`, `poll`, `epoll`, `kqueue`), which is how nginx, Node.js and Redis handle many connections
on few threads.

## Core Idea

```text
server                                  client
socket()                                socket()
bind(("0.0.0.0", 9000))
listen(backlog)
accept()  <-------- three-way handshake --------  connect(("server", 9000))
  returns a NEW socket for this client
recv() / send()   <------- byte stream ------->   send() / recv()
close()                                          close()
```

The listening socket only accepts; each accepted socket carries one conversation.

## Details

### An echo server with length-prefixed framing

```python
import socket
import struct
import threading


def send_msg(sock, payload: bytes):
    sock.sendall(struct.pack("!I", len(payload)) + payload)          # 4-byte big-endian length, then the bytes


def recv_exact(sock, n):
    data = b""
    while len(data) < n:                                              # recv may return fewer bytes than asked
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("peer closed")
        data += chunk
    return data


def recv_msg(sock):
    (length,) = struct.unpack("!I", recv_exact(sock, 4))
    return recv_exact(sock, length)


def serve(listener):
    while True:
        try:
            conn, _ = listener.accept()                               # a new socket per client
        except OSError:
            return                                                    # listener closed: stop
        with conn:
            msg = recv_msg(conn)
            send_msg(conn, msg.upper())


listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
listener.bind(("127.0.0.1", 0))                                       # port 0: the OS picks a free port
listener.listen()
port = listener.getsockname()[1]
threading.Thread(target=serve, args=(listener,), daemon=True).start()

replies = []
for word in (b"hello", b"tcp is a byte stream"):
    with socket.create_connection(("127.0.0.1", port), timeout=5) as client:
        send_msg(client, word)
        replies.append(recv_msg(client))
        client_port = client.getsockname()[1]
        assert client_port != port                                     # the client side uses an ephemeral port
listener.close()
assert replies == [b"HELLO", b"TCP IS A BYTE STREAM"]
```

Without framing, two quick `send` calls can arrive as one `recv`, or one large `send` as several.

### Serving many clients

| Model | How | Limits | Examples |
|---|---|---|---|
| Thread (or process) per connection | `accept`, then hand the socket to a thread | Thousands of threads cost memory and context switches | Classic Apache, Java servlet containers |
| Thread pool | A fixed set of workers takes accepted sockets | A slow client ties up a worker | Tomcat |
| Event loop with non-blocking I/O | One thread asks the kernel which sockets are ready (`epoll`) and handles each without blocking | CPU-heavy work blocks the loop; offload it | nginx, Node.js, Redis, Python `asyncio` |
| Lightweight threads | Blocking-style code on green threads multiplexed over an event loop | — | Go goroutines, Java virtual threads |

`select` scans every descriptor on each call (`O(n)`, and limited to 1,024 descriptors); `poll` removes the limit;
`epoll` (Linux) and `kqueue` (BSD, macOS) return only ready descriptors, so the cost does not grow with idle
connections. That is the answer to the **C10K problem** (10,000 concurrent connections on one server).

### Useful details

* **Backlog:** the queue of completed handshakes waiting for `accept`; when full, new SYNs are dropped or refused.
* **`SO_REUSEADDR`:** lets a restarted server bind its port while old connections sit in TIME_WAIT.
* **Nagle's algorithm** batches small writes; `TCP_NODELAY` disables it for latency-sensitive protocols.
* **UDP sockets** (`SOCK_DGRAM`) use `sendto` and `recvfrom` with no connection; each call is one datagram.
* **Unix domain sockets** use a file path instead of IP and port, for fast local IPC.

### Rapid-fire

| Question | Answer |
|---|---|
| Socket | the (IP, port, protocol) endpoint a program reads and writes |

## Interview Questions

### Q: What is a socket, and what identifies a TCP connection (the 4-tuple)?

A socket is an endpoint the OS gives a program for sending and receiving network data, used through a file
descriptor. A listening socket is bound to a local IP and port; each accepted connection gets its own socket. A TCP
connection is uniquely identified by source IP, source port, destination IP and destination port (with the
protocol), so many clients can connect to port 443 at once: their source addresses or ports differ.

*Follow-ups:* how many connections can a client open to one server port (limited by its ephemeral port range, about
28,000 on Linux by default, per destination IP and port).

### Q: Walk through socket, bind, listen, accept and connect.

The server creates a socket, binds it to an address and port, and calls listen to mark it passive with a backlog.
`accept` blocks until a client has completed the three-way handshake, then returns a new connected socket. The
client creates a socket and calls `connect`, which performs the handshake (the OS picks an ephemeral source port).
Both sides then read and write until one closes.

*Follow-ups:* why does `accept` return a new socket (the listening socket must stay free to accept further clients).

### Q: Blocking vs non-blocking I/O; what do select, poll and epoll solve?

A blocking call such as `recv` puts the thread to sleep until data arrives, so serving many clients needs many
threads. Non-blocking sockets return immediately with "would block", and the program asks the kernel which sockets
are ready using `select`, `poll` or `epoll`, then handles only those. That lets one thread manage thousands of mostly
idle connections. `epoll` scales best because it returns only ready descriptors instead of scanning all of them.

*Follow-ups:* level-triggered vs edge-triggered `epoll` (repeat notifications while data remains vs one notification
per change; edge-triggered requires draining the socket).

### Q: Write a minimal TCP echo server.

Create a socket, bind it to a port, listen, then loop: accept a connection, read from it, write the same bytes back,
and close it, handling each connection in a thread or through an event loop to serve several at once. The code above
does this with a 4-byte length prefix so each message is read completely, and it uses port 0 so the OS picks a free
port.

*Follow-ups:* what happens if the client closes mid-message (`recv` returns empty bytes; treat it as end of stream).

## Gotchas

* `recv(n)` may return fewer than `n` bytes; loop until you have a full message.
* `send` may send only part of the buffer; use `sendall` or loop.
* A server that closes first accumulates TIME_WAIT sockets; that is normal, not a leak.
* One blocking call (a slow database query) inside an event loop stalls every connection on it.

## Where I Used It

Not used in a project yet at the raw socket level. My backends use HTTP servers and Kafka clients that sit on top of
this API.

## Related

* [Computer Networks index](README.md)
* Previous: [HTTPS, TLS and Web Security](09_TLS_and_Web_Security.md)
* Next: [What Happens When You Type a URL](11_Type_a_URL.md)
* [OS: Inter-Process Communication](../OS/11_IPC.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 2.7 (socket programming with UDP and TCP).
Stevens, Fenner and Rudoff, *UNIX Network Programming, Volume 1* (3rd ed.), ch. 4-6 (elementary TCP sockets, I/O
multiplexing). Linux man pages `socket(7)`, `tcp(7)` and `epoll(7)`. Dan Kegel, "The C10K problem".
