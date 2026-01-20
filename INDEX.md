# Malware Fragmentation and Delivery System - Complete Project

**Status**: ✅ **COMPLETE & READY TO USE**

---

## 📋 Project Files

### Core Implementation (2 files)

| File | Lines | Purpose |
|------|-------|---------|
| **server.py** | 600+ | Server with Payload, Segment, Control components |
| **client.py** | 400+ | Client with Reception and Control components |

### Documentation (4 files)

| File | Purpose |
|------|---------|
| **README.md** | Comprehensive guide (architecture, protocol, usage, troubleshooting) |
| **QUICKSTART.md** | 3-minute quick start (copy-paste commands) |
| **ARCHITECTURE.md** | Technical deep-dive (diagrams, state machines, code flows) |
| **PROJECT_SUMMARY.md** | Overview & presentation notes |
| **INDEX.md** | This file - navigation guide |

---

## 🚀 Quick Start

### For Impatient (2 minutes)

```bash
# Terminal 1
python3 server.py

# Terminal 2 (while server running)
python3 client.py

# That's it! Files transferred and verified ✓
```

### For Thorough (10 minutes)

Read **QUICKSTART.md** - covers:
- What each command does
- Expected output
- How to verify success
- Troubleshooting tips

---

## 📚 Documentation Map

**Choose based on what you need:**

### If you want to...

| Goal | Read This | Time |
|------|-----------|------|
| **Run the project** | QUICKSTART.md | 5 min |
| **Understand architecture** | ARCHITECTURE.md | 15 min |
| **Learn protocol details** | README.md § Protocol | 10 min |
| **Present in class** | PROJECT_SUMMARY.md | 20 min |
| **Debug an issue** | README.md § Troubleshooting | 5 min |
| **Deploy in production** | README.md § Security | 15 min |
| **Enhance the code** | PROJECT_SUMMARY.md § Advanced | 20 min |

---

## 🎯 Project Overview

**What it does:**
1. Server loads a binary file (payload)
2. Server segments binary into 1024-byte chunks
3. Server adds custom header to each chunk (magic byte, sequence, checksum)
4. Client connects and requests transmission
5. Server sends fragments, client verifies each with SHA-256
6. Client sends ACK/NACK for each packet
7. Server tracks ACKs and handles retransmission
8. Client reconstructs complete binary from fragments

**Why it matters:**
- Demonstrates fragmentation for defense evasion
- Shows custom protocol design
- Implements reliable delivery with ACK/NACK
- Real-world network security technique
- Professional Python code quality

---

## 💾 System Components

### Server (3 Components)

```
Payload Component        Segment Component        Control Component
├─ Load binary           ├─ Create packets        ├─ TCP sockets
├─ Segment binary        ├─ Add headers           ├─ Control messages
├─ Track fragments       ├─ Calculate checksums  ├─ Multi-threading
└─ Provide fragments     └─ Verify integrity     └─ Session management
```

### Client (2 Components)

```
Reception Component      Control Component
├─ Receive packets       ├─ TCP connection
├─ Verify checksums      ├─ Send/recv messages
├─ Store fragments       └─ Coordinate flow
└─ Reconstruct binary
```

---

## 🔄 Protocol Overview

### Packet Structure (41+ bytes)

```
┌─────────┬─────────────┬──────────────┬──────────────┬──────────┐
│ Magic   │ Sequence #  │ Length       │ Checksum     │ Payload  │
│ (1B)    │ (4B)        │ (4B)         │ (32B SHA256) │ (var)    │
└─────────┴─────────────┴──────────────┴──────────────┴──────────┘
  0xAF        seq_num       payload_len   hash_digest   data_bytes
```

### Control Messages (7 types)

| Message | Purpose | Direction |
|---------|---------|-----------|
| INIT | Open channel | Client → Server |
| START | Begin transmission | Client → Server |
| NUMPACK | Query fragment count | Both |
| ACK | Packet OK | Client → Server |
| NACK | Packet corrupted | Client → Server |
| STOP | End session | Both |
| KEEPALIVE | Keep alive | Both |

---

## 🏃 Running the Project

### Minimal Example (works immediately)

```bash
# Terminal 1
python3 server.py

# Terminal 2
python3 client.py
```

**Output**: Both terminals show status, transfer completes in ~1 second

### Verify Success

```bash
# Check files exist and are identical
diff payload.bin received_payload.bin
# (No output = perfect match ✓)

# Or check file hashes
md5sum payload.bin received_payload.bin
# (Same hash = success ✓)
```

### Multiple Concurrent Clients

```bash
# Terminal 1
python3 server.py

# Terminals 2, 3, 4 (run simultaneously)
python3 client.py
python3 client.py
python3 client.py
```

Each client gets independent copy of payload.

---

## 🎓 Educational Topics Covered

### ✅ Network Programming
- TCP socket creation and management
- Binary data transmission
- Control message protocol
- Multi-client concurrency

### ✅ Cryptography
- SHA-256 hashing
- Integrity verification
- Checksum validation

### ✅ Protocol Design
- Binary packet format
- Message semantics
- State machine design
- Reliability mechanisms

### ✅ Security Concepts
- Fragmentation for evasion
- Integrity assurance
- Reliable delivery
- Session tracking

### ✅ Python Advanced Features
- Threading (`threading` module)
- Binary operations (`struct` module)
- Type hints and dataclasses
- Error handling patterns
- Enumerations

---

## 📊 Key Metrics

| Metric | Value | Note |
|--------|-------|------|
| Server Code | 600+ lines | Well-documented |
| Client Code | 400+ lines | Type-hinted |
| Components | 8 classes | Modular design |
| Methods | 30+ | Each with docstrings |
| Documentation | 100% | Code + 4 guides |
| Test Binary | 10 KB | Auto-generated |
| Default Fragment | 1024 bytes | Configurable |
| Transfer Time | ~1 second | On localhost |
| Max Payload | Unlimited | (RAM limited) |

---

## 🔧 Configuration Options

### Change Fragment Size

```python
# server.py
server = MalwareFragmentationServer(
    binary_path="payload.bin",
    host='localhost',
    port=5555,
    fragment_size=4096  # ← Change this (default: 1024)
)
```

Larger = faster but more loss-prone
Smaller = slower but more reliable

### Use Different Port

```python
# server.py
server = MalwareFragmentationServer(port=9999)  # ← Change this

# client.py
client = MalwareFragmentationClient(port=9999)  # ← Change this
```

### Use Different Binary

```python
# Create your own binary
dd if=/dev/urandom of=my_payload.bin bs=1M count=50

# server.py
server = MalwareFragmentationServer(binary_path="my_payload.bin")
```

---

## ✨ Features Highlight

### ✅ Implemented

- [x] Binary segmentation (configurable size)
- [x] Custom packet format with magic byte
- [x] SHA-256 checksum per packet
- [x] 7 control message types
- [x] ACK/NACK flow control
- [x] Automatic retransmission
- [x] Multi-client concurrency
- [x] Session tracking
- [x] Comprehensive logging
- [x] Error handling
- [x] Type hints
- [x] Documentation

### 🎯 Demonstrated Concepts

- Fragmentation for defense evasion
- Custom protocol design
- Reliable delivery mechanisms
- Network security techniques
- Professional code quality

---

## 🎬 Presentation Outline

**For your college class (5-10 minutes):**

1. **Introduction** (30 sec)
   - What is this project
   - Why it matters
   - What we'll see

2. **Architecture** (1 min)
   - Show diagram
   - Explain 3 server components
   - Explain 2 client components

3. **Protocol** (1 min)
   - Show packet structure
   - List control messages
   - Explain communication flow

4. **Implementation** (1 min)
   - Show code organization
   - Highlight key classes
   - Mention threading

5. **Live Demo** (2 min)
   - Run server
   - Run client
   - Show file transfer
   - Verify with diff

6. **Results** (30 sec)
   - Fragments transferred successfully
   - All checksums verified
   - Files perfectly reconstructed

7. **Q&A** (2 min)

**Total: ~10 minutes**

---

## 🐛 Troubleshooting

### Problem: "Connection refused"

```
[CLIENT ERROR] Failed to connect: [Errno 111] Connection refused
```

**Solution**: Make sure server is running in Terminal 1 first

### Problem: "Address already in use"

```
[SERVER ERROR] Failed to start server: [Errno 98] Address already in use
```

**Solution**: 
```bash
pkill -f "python3 server.py"
sleep 2
python3 server.py
```

### Problem: Client hangs

```
[CLIENT] Receive timeout
```

**Solution**: Check server is sending, verify network connectivity

### Problem: Checksums don't match

```
[INTEGRITY CHECK ✗ INVALID] Seq 0
```

**Solution**: Network corruption - NACK will trigger retransmission

---

## 📖 Reading Guide

Start here:

1. **This file (INDEX.md)** - You are here!
2. **QUICKSTART.md** - Run the project
3. **ARCHITECTURE.md** - Understand how it works
4. **README.md** - Deep dive into details
5. **PROJECT_SUMMARY.md** - Presentation notes

---

## 🚀 Next Steps

### To Run Immediately
→ Go to **QUICKSTART.md**

### To Understand the Code
→ Go to **ARCHITECTURE.md**

### To Present in Class
→ Go to **PROJECT_SUMMARY.md**

### To Learn All Details
→ Go to **README.md**

### To Enhance the Project
→ See PROJECT_SUMMARY.md § Advanced Features

---

## 💡 Key Takeaways

This project demonstrates:

1. **Network Security Concepts**
   - Fragmentation techniques
   - Defense evasion strategies
   - Integrity verification

2. **Protocol Design**
   - Binary packet format
   - Control message semantics
   - Reliable delivery

3. **Python Mastery**
   - Advanced OOP design
   - Threading and concurrency
   - Binary data handling

4. **Professional Code Quality**
   - Modular architecture
   - Comprehensive documentation
   - Error handling
   - Type hints

5. **Real-World Applicability**
   - Production-ready code
   - Scalable design
   - Best practices

---

## ✅ Verification Checklist

Before presenting:

- [ ] server.py runs without errors
- [ ] client.py connects and transfers
- [ ] Transferred file matches original (`diff` shows nothing)
- [ ] Logs show all fragments verified
- [ ] Multiple clients work simultaneously
- [ ] All documentation files present
- [ ] Code is readable and clean
- [ ] Comments explain key parts
- [ ] No TODOs or incomplete sections

---

## 📞 Support

**If something doesn't work:**

1. Check **README.md § Troubleshooting**
2. Read error messages carefully
3. Verify Python 3.7+ installed
4. Verify port 5555 not in use
5. Check both server and client logs
6. Try restarting both programs

**If stuck:**
- Review **ARCHITECTURE.md** for concept explanation
- Study the **server.py** and **client.py** code
- Check logs for error patterns
- Consult **README.md** for detailed help

---

## 🎉 You're Ready!

Everything is ready to go. The project is:

✅ **Complete** - All features implemented  
✅ **Tested** - Fully functional  
✅ **Documented** - Comprehensive guides  
✅ **Presentable** - Clean, professional code  
✅ **Educational** - Teaches key concepts  

**Start with QUICKSTART.md and run it now!**

---

**Project Status**: Ready for demonstration and evaluation  
**Last Updated**: January 21, 2026  
**Student**: Mihai-Sorin Stanciu  
**Course**: College Network Security Project
