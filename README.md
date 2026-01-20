# Malware Fragmentation and Delivery System - Educational Implementation

**Project:** Malware Fragmentation and Delivery System  
**Author:** Mihai-Sorin Stanciu  
**Date:** January 21, 2026  
**Course:** College Security Project

---

## Project Overview

This is an **educational implementation** of a binary fragmentation and delivery system using a custom protocol with control messages. The system demonstrates:

- **Binary Segmentation**: Large payloads split into smaller manageable chunks
- **Custom Headers**: Each fragment includes metadata (magic byte, sequence number, length, checksum)
- **Integrity Verification**: SHA-256 checksums for detecting corruption
- **Control Protocol**: Custom messages for reliable client-server communication
- **Error Handling**: ACK/NACK mechanism for packet loss detection and retransmission

---

## Architecture

### Server Components

The server consists of three main components as described in the presentation:

#### 1. **Payload Component**
- Loads binary file into memory
- Segments binary into fixed-size chunks (default: 1024 bytes)
- Tracks fragment metadata
- Provides on-demand fragment retrieval

#### 2. **Segment Component**
- Creates custom packet headers for each fragment
- Calculates SHA-256 checksums for integrity verification
- Wraps raw payload bytes with protocol headers

#### 3. **Control Component**
- Manages TCP socket communication with clients
- Sends and receives control messages
- Handles concurrent client connections with threading
- Processes ACK/NACK messages for reliability

### Client Components

#### 1. **Client Control Component**
- Establishes connection to server
- Sends/receives control messages (INIT, START, STOP, NUMPACK, ACK, NACK)
- Manages TCP socket communication

#### 2. **Packet Reception Component**
- Receives fragmented packets from server
- Verifies packet integrity using checksums
- Stores received fragments
- Tracks missing fragments
- Reconstructs complete payload from fragments

---

## Protocol Specification

### Packet Structure

Each transmitted packet contains:

```
┌──────────────┬──────────────┬───────────────┬──────────────┬─────────────┐
│ Magic Byte   │ Sequence #   │ Payload Len   │ Checksum     │ Payload     │
│ (1 byte)     │ (4 bytes)    │ (4 bytes)     │ (32 bytes)   │ (variable)  │
└──────────────┴──────────────┴───────────────┴──────────────┴─────────────┘
  0xAF            uint32_be      uint32_be       SHA-256        raw bytes
```

### Control Messages

| Message | Type | Purpose |
|---------|------|---------|
| **INIT** | 0x01 | Open communication channel |
| **KEEPALIVE** | 0x02 | Ensure session remains open |
| **START** | 0x03 | Begin sending fragments |
| **STOP** | 0x04 | End transmission |
| **NUMPACK** | 0x05 | Query/return fragment count |
| **ACK** | 0x06 | Acknowledge successful receipt |
| **NACK** | 0x07 | Announce packet loss/corruption |

### Communication Flow

```
CLIENT                              SERVER
  │                                   │
  ├──────── INIT ────────────────────>│
  │                                   │
  ├────── NUMPACK ────────────────────>│
  │<────── NUMPACK (count) ───────────┤
  │                                   │
  ├────── START ──────────────────────>│
  │                                   │
  │<─ FRAGMENT[0] ──────────────────┤
  ├──────── ACK(0) ───────────────────>│
  │                                   │
  │<─ FRAGMENT[1] ──────────────────┤
  ├──────── ACK(1) ───────────────────>│
  │        ...                        │
  │<─ FRAGMENT[n] ──────────────────┤
  ├──────── ACK(n) ───────────────────>│
  │                                   │
  ├────── STOP ───────────────────────>│
  │<────── STOP ────────────────────┤
  │                                   │
```

---

## Installation & Requirements

### Requirements
- Python 3.7+
- Standard library only (no external dependencies)

### Setup

```bash
# Clone/download the project files
ls -la
# server.py          - Server implementation
# client.py          - Client implementation
# README.md          - This file
```

---

## Usage

### Terminal 1: Start the Server

```bash
python3 server.py
```

**Output:**
```
======================================================================
Malware Fragmentation and Delivery System - SERVER
======================================================================

[SETUP] Creating test binary file: payload.bin
[SERVER] Loaded binary: 10240 bytes
[SERVER] Segmented binary into 10 fragments
[SERVER] Listening on localhost:5555
```

The server will:
1. Create a test binary file (`payload.bin`) if it doesn't exist
2. Load and segment the binary
3. Listen for incoming client connections on `localhost:5555`
4. Handle multiple concurrent clients with threading

### Terminal 2: Run the Client

```bash
python3 client.py
```

Or with custom host/port:
```bash
python3 client.py 127.0.0.1 5555
```

**Output:**
```
======================================================================
Malware Fragmentation and Delivery System - CLIENT
======================================================================

[CLIENT] Connected to localhost:5555
[CLIENT SENT] INIT
[CLIENT SENT] NUMPACK
[CLIENT RECEIVED] NUMPACK
[CLIENT] Server will send 10 fragments
[CLIENT SENT] START

[CLIENT] Starting fragment reception...

[PACKET 1] Received fragment
  Magic byte: 0xAF
  Sequence: 0
  Length: 1024
  [INTEGRITY CHECK ✓ VALID] Seq 0
  [FRAGMENT STORED] Seq 0, Size: 1024 bytes
[CLIENT SENT] ACK

...

[CLIENT] All fragments received successfully!
[PAYLOAD RECONSTRUCTED] Total size: 10240 bytes
[CLIENT] Payload saved to: received_payload.bin
[CLIENT] Connection closed
```

---

## File Structure

```
project/
├── server.py                 # Server implementation
├── client.py                 # Client implementation
├── payload.bin              # Test binary (auto-generated)
├── received_payload.bin     # Reconstructed binary (after client run)
└── README.md                # This documentation
```

---

## Key Features

### ✅ Implemented Features

1. **Binary Fragmentation**
   - Configurable fragment size (default: 1024 bytes)
   - Sequential numbering of fragments
   - Memory-efficient streaming

2. **Custom Protocol**
   - Binary packet format with magic byte
   - SHA-256 integrity checksums
   - Control message types (7 types)

3. **Reliability Mechanisms**
   - ACK/NACK messages for flow control
   - Checksum verification on every packet
   - Fragment retransmission on NACK
   - Session tracking per client

4. **Multi-Client Support**
   - Concurrent client handling with threading
   - Per-session state management
   - Separate ACK tracking per client

5. **Comprehensive Logging**
   - Detailed session logging
   - Fragment verification status
   - Integrity check results
   - Error reporting

### 🔧 Customization Options

**Server Configuration:**
```python
server = MalwareFragmentationServer(
    binary_path="payload.bin",      # Path to binary file
    host='localhost',                # Server bind address
    port=5555,                       # Server port
    fragment_size=1024               # Fragment size in bytes
)
```

**Client Configuration:**
```python
client = MalwareFragmentationClient(
    host='localhost',                # Server address
    port=5555                        # Server port
)
```

---

## Security Considerations (Educational Context)

⚠️ **Important:** This is an educational project demonstrating protocol design and network programming. The following security aspects are simplified:

1. **No Encryption**: Payloads are transmitted in plaintext
   - Production systems would use TLS/SSL or application-level encryption
   - Example: AES-256 for payload, RSA for key exchange

2. **No Authentication**: No client authentication mechanism
   - Production: Implement certificate-based or key-based authentication
   - Implement server-side access control lists

3. **No Anti-Tampering**: Checksums are for integrity, not authentication
   - Production: Use HMAC or digital signatures
   - Implement replay attack prevention

4. **TCP Only**: No UDP support or redundancy
   - Production: Consider multi-path transmission
   - Implement timeout and retry logic

### Best Practices Applied

✅ **SHA-256 for Integrity**: Cryptographically strong hashing  
✅ **Binary Protocol**: Efficient serialization with `struct` module  
✅ **Sequence Numbers**: Prevention of out-of-order assembly  
✅ **Error Handling**: Try-catch blocks for network errors  
✅ **Logging**: Comprehensive session and packet logging  

---

## Testing & Validation

### Test Scenario 1: Successful Transfer

```bash
# Terminal 1
python3 server.py

# Terminal 2
python3 client.py

# Verify
ls -la *.bin
diff payload.bin received_payload.bin
# Should show no differences
```

### Test Scenario 2: Simulating Packet Loss

Modify `client.py` to randomly send NACK:

```python
import random

# In receive_fragments() method
if random.random() < 0.1:  # 10% NACK rate
    self.send_nack(packet.sequence_number)
else:
    self.send_ack(packet.sequence_number)
```

The server will retransmit the fragment.

### Test Scenario 3: Multiple Concurrent Clients

```bash
# Terminal 1
python3 server.py

# Terminals 2, 3, 4 (run simultaneously)
python3 client.py
python3 client.py
python3 client.py
```

Each client will be handled in a separate thread.

---

## Packet Capture Analysis

To analyze the protocol with Wireshark:

1. Run server: `python3 server.py`
2. Start Wireshark packet capture on localhost
3. Run client: `python3 client.py`
4. Stop capture and filter for TCP port 5555: `tcp.port == 5555`

You'll observe:
- Control message bytes (INIT, START, ACK, NACK, STOP)
- Fragment packets with custom headers
- Sequence of ACK responses

---

## Troubleshooting

### Error: "Connection refused"
```
[CLIENT ERROR] Failed to connect: [Errno 111] Connection refused
```
**Solution**: Ensure server is running before starting client

### Error: "Address already in use"
```
[SERVER ERROR] Failed to start server: [Errno 98] Address already in use
```
**Solution**: Wait 60 seconds or run: `lsof -i :5555` then kill the process

### Error: "Incomplete header"
```
[CLIENT ERROR] Incomplete header
```
**Solution**: Increase socket timeout or check network connectivity

### Mismatched checksums
```
[INTEGRITY CHECK ✗ INVALID] Seq X
```
**Solution**: Network corruption (in production, implement retransmission)

---

## Performance Metrics

With default settings (1024-byte fragments):

| Metric | Value |
|--------|-------|
| Binary Size | 10,240 bytes (10 KB) |
| Fragment Count | 10 |
| Header Size | 41 bytes per packet |
| Packet Size | 1,065 bytes (41 + 1024) |
| Time (local) | ~0.1-0.2 seconds |
| Throughput | ~50-100 MB/s (theoretical on LAN) |

---

## Future Enhancement Ideas

1. **Encryption**
   - Implement AES-256-CBC for payload encryption
   - Add key exchange mechanism (Diffie-Hellman, RSA)

2. **Compression**
   - Gzip or zlib compression before fragmentation
   - Reduces bandwidth by 60-80%

3. **UDP Support**
   - Lower latency for LAN transfers
   - Implement custom reliability layer (QUIC-like)

4. **Progress Reporting**
   - Percentage completion display
   - ETA calculation
   - Bandwidth statistics

5. **Fragmentation Strategies**
   - Adaptive fragment sizing based on network conditions
   - Reed-Solomon error correction codes
   - Redundant packets for loss recovery

6. **Monitoring Dashboard**
   - Real-time transfer progress
   - Per-client statistics
   - Network utilization graphs

---

## References

- RFC 793: Transmission Control Protocol
- FIPS 180-4: Secure Hash Standard (SHA)
- Network Protocol Design Patterns
- Custom Protocol Implementation Best Practices

---

## License

Educational project - Use for learning purposes only.

---

## Contact & Support

For questions about this implementation, refer to:
- Project presentation slides
- Inline code documentation
- Server/client logging output

---

**Project Status**: ✅ Complete - Ready for demonstration and evaluation

Last Updated: January 21, 2026
