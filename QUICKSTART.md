# Quick Start Guide

## 🚀 Running the Project in 3 Minutes

### Step 1: Prepare the Environment

```bash
# Navigate to project directory
cd your_project_folder

# Verify Python version (3.7+)
python3 --version

# Verify files exist
ls -la server.py client.py README.md
```

### Step 2: Start the Server

**Terminal/Console 1:**

```bash
python3 server.py
```

**Expected Output:**
```
======================================================================
Malware Fragmentation and Delivery System - SERVER
======================================================================

[SETUP] Creating test binary file: payload.bin
[SERVER] Loaded binary: 10240 bytes
[SERVER] Segmented binary into 10 fragments
[SERVER] Listening on localhost:5555

[SESSION] Starting session: 127.0.0.1:54321
```

✅ **Server is running and waiting for clients**

### Step 3: Run the Client

**Terminal/Console 2 (keep server running):**

```bash
python3 client.py
```

**Expected Output:**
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

... (more fragments) ...

[PACKET 10] Received fragment
  Magic byte: 0xAF
  Sequence: 9
  Length: 1024
  [INTEGRITY CHECK ✓ VALID] Seq 9
  [FRAGMENT STORED] Seq 9, Size: 1024 bytes
[CLIENT SENT] ACK

[CLIENT] Reception complete. Received 10 fragments

[CLIENT] All fragments received successfully!
[PAYLOAD RECONSTRUCTED] Total size: 10240 bytes
[CLIENT] Payload saved to: received_payload.bin
[CLIENT SENT] STOP
[CLIENT] Connection closed
```

✅ **Transfer successful!**

### Step 4: Verify the Transfer

**Terminal/Console 3 (or after client completes):**

```bash
# Check files were created
ls -la *.bin

# Compare original and received payloads
diff payload.bin received_payload.bin
# (No output = files are identical ✓)

# Or verify file sizes
md5sum payload.bin received_payload.bin
# (Same MD5 hash = identical ✓)
```

---

## 📊 What Happened?

### Server Processing
1. Created test binary (10 KB) → `payload.bin`
2. Segmented into 10 fragments × 1024 bytes each
3. Waited for client connection

### Client Processing
1. Connected to server on `localhost:5555`
2. Sent `INIT` control message
3. Requested fragment count with `NUMPACK`
4. Requested transmission start with `START`
5. Received 10 fragments sequentially
6. Verified each fragment's SHA-256 checksum
7. Sent `ACK` for each successful fragment
8. Reconstructed original binary from fragments
9. Saved reconstructed file → `received_payload.bin`
10. Sent `STOP` control message

### Network Protocol Used
- **TCP** on `localhost:5555`
- **Binary packet format**: Magic Byte (0xAF) + Sequence + Length + SHA-256 + Payload
- **7 control messages**: INIT, START, STOP, NUMPACK, ACK, NACK, KEEPALIVE

---

## 🔧 Advanced Usage

### Using Different Port

**Server:**
```bash
# Modify server.py line:
# server = MalwareFragmentationServer(port=9999)
python3 server.py
```

**Client:**
```bash
python3 client.py localhost 9999
```

### Using Different Binary File

**Create test binary (100 MB):**
```bash
dd if=/dev/urandom of=large_payload.bin bs=1M count=100
```

**Server:**
```python
# Modify server.py:
server = MalwareFragmentationServer(
    binary_path="large_payload.bin",
    fragment_size=4096  # Larger fragments = faster transfer
)
server.run()
```

### Multiple Concurrent Clients

**Terminal 1 - Server:**
```bash
python3 server.py
```

**Terminals 2, 3, 4 - Multiple Clients (run simultaneously):**
```bash
python3 client.py
python3 client.py
python3 client.py
```

Each client receives an independent copy of the payload!

---

## 📝 Presentation Checklist

For your college project presentation:

- [x] **Project Overview**: Binary fragmentation and delivery system
- [x] **Architecture**: Server (Payload, Segment, Control) + Client (Reception, Control)
- [x] **Protocol Design**: Custom packet format with magic byte, sequence, checksum
- [x] **Control Messages**: 7 message types for reliable communication
- [x] **Integrity Verification**: SHA-256 checksums per fragment
- [x] **Error Handling**: ACK/NACK mechanism
- [x] **Multi-Client Support**: Concurrent sessions with threading
- [x] **Live Demonstration**: Working server-client transfer
- [x] **Code Quality**: Well-documented, modular design
- [x] **Testing**: Validation of transferred files

---

## 🎓 Learning Points to Explain

1. **Binary Segmentation**
   - Why split large files? (memory efficiency, network reliability)
   - Fixed vs. variable fragment sizes
   - Trade-offs between speed and complexity

2. **Custom Protocol Design**
   - Protocol specification and packet format
   - Control message types and semantics
   - Client-server communication flow

3. **Network Security**
   - Integrity verification (checksums)
   - Sequence numbers for ordering
   - ACK/NACK for reliability
   - Future: encryption, authentication

4. **Python Implementation**
   - Socket programming (TCP)
   - Binary data handling (`struct` module)
   - Threading for concurrency
   - Hashing and checksums

5. **Defense Evasion Context** (from presentation)
   - Fragmentation for detection evasion
   - Custom protocol to avoid signature detection
   - Reliable delivery despite network issues

---

## ✅ Troubleshooting Common Issues

### Issue: "Connection refused"
```
[CLIENT ERROR] Failed to connect: [Errno 111] Connection refused
```
**Fix**: Make sure server is running in Terminal 1 first

### Issue: "Address already in use"
```
[SERVER ERROR] Failed to start server: [Errno 98] Address already in use
```
**Fix**: Kill previous Python process: `pkill -f "python3 server.py"`

### Issue: "Incomplete header"
```
[CLIENT ERROR] Incomplete header
```
**Fix**: Increase timeout or verify network connectivity

### Issue: Checksum mismatch
```
[INTEGRITY CHECK ✗ INVALID] Seq 0
```
**Fix**: Network interference - NACK is sent and fragment is retransmitted

### Issue: Missing fragments
```
[CLIENT] Missing fragments: {2, 5, 8}
```
**Fix**: Continue receiving - retransmission in progress

---

## 📈 Performance Tips

### For Large Files (>100 MB)
```python
fragment_size=8192  # Larger fragments = faster transfer
```

### For Unreliable Networks
```python
fragment_size=512  # Smaller fragments = fewer retransmissions
```

### For LAN Transfer (low latency)
```python
# Remove artificial delays in server.py
# Comment out: time.sleep(0.01)
```

---

## 🎬 Live Demo Script

**For your presentation:**

```
1. Open 2 terminals side by side
2. Terminal A: "python3 server.py"
3. [Wait for "Listening on localhost:5555"]
4. Terminal B: "python3 client.py"
5. [Watch fragments being transferred and verified]
6. Terminal C: "diff payload.bin received_payload.bin"
7. [Show identical files = successful transfer]
```

**Total time: ~5 seconds** ✨

---

## 📚 Files Reference

| File | Purpose |
|------|---------|
| `server.py` | Main server implementation (Payload, Segment, Control components) |
| `client.py` | Main client implementation (Reception, Control components) |
| `README.md` | Comprehensive documentation |
| `QUICKSTART.md` | This file |
| `payload.bin` | Test binary (auto-created, 10 KB) |
| `received_payload.bin` | Reconstructed binary (created after client run) |

---

## 🚀 Next Steps

1. **Understand the Code**
   - Read through `server.py` and `client.py`
   - Understand packet structure in `FragmentPacket` class
   - Study control message handling

2. **Run Examples**
   - Basic transfer (steps above)
   - Multiple concurrent clients
   - Large file transfer

3. **Experiment & Enhance**
   - Modify fragment size
   - Add encryption
   - Implement packet loss simulation
   - Add progress bar

4. **Present & Evaluate**
   - Demonstrate live transfer
   - Explain architecture and protocol
   - Discuss security implications
   - Answer questions

---

**You're ready to run the project! 🎉**

Start with Step 1 above and follow through Step 4.
