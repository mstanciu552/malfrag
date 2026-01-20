# Architecture & Protocol Documentation

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                     NETWORK (TCP localhost:5555)                     │
└─────────────────────────────────────────────────────────────────────┘
                              ▲  ▼
            ┌─────────────────┴──┴──────────────────┐
            │                                        │
      ┌─────▼─────┐                          ┌──────▼──────┐
      │   SERVER  │                          │   CLIENT    │
      └─────┬─────┘                          └──────┬──────┘
            │                                       │
      ┌─────▼──────────────────────────┐     ┌─────▼──────────────┐
      │  Server Components             │     │ Client Components  │
      │  ┌────────────────────────┐    │     │ ┌────────────────┐ │
      │  │ Payload Component      │    │     │ │ Reception      │ │
      │  │ • Load binary          │    │     │ │ • Verify SHA   │ │
      │  │ • Segment (1KB each)   │    │     │ │ • Store frags  │ │
      │  │ • Track fragments      │    │     │ │ • Track ACK    │ │
      │  └────────────────────────┘    │     │ └────────────────┘ │
      │  ┌────────────────────────┐    │     │ ┌────────────────┐ │
      │  │ Segment Component      │    │     │ │ Control        │ │
      │  │ • Add magic byte       │    │     │ │ • Send/recv    │ │
      │  │ • Add sequence number  │    │     │ │   control msgs │ │
      │  │ • Add SHA-256 checksum │    │     │ │ • Connect TCP  │ │
      │  │ • Wrap payload         │    │     │ └────────────────┘ │
      │  └────────────────────────┘    │     └────────────────────┘
      │  ┌────────────────────────┐    │
      │  │ Control Component      │    │
      │  │ • TCP socket listen    │    │
      │  │ • Handle ctrl msgs     │    │
      │  │ • Multi-client thread  │    │
      │  │ • Send/recv packets    │    │
      │  └────────────────────────┘    │
      └──────────────────────────────────┘
```

---

## Packet Structure Detailed

### Fragment Packet Format

```
BYTE OFFSET    FIELD               SIZE      FORMAT      DESCRIPTION
───────────────────────────────────────────────────────────────────
0              Magic Byte          1 byte    0xAF        Identifies fractionated payload
1-4            Sequence Number     4 bytes   uint32_be   Fragment order (0 to N-1)
5-8            Payload Length      4 bytes   uint32_be   Size of actual payload in bytes
9-40           Checksum            32 bytes  SHA-256     Integrity verification hash
41+            Payload Data        variable  raw bytes   Fragment content
```

### Example Packet (Fragment 0, 100 bytes of data)

```
┌─────┬──────┬──────┬──────────────────────────────┬─ ... ─────┐
│ AF  │ 0000 │ 0064 │ <32-byte SHA-256 hash>       │  100 bytes │
└─────┴──────┴──────┴──────────────────────────────┴─ ... ─────┘
  0xAF     0        100        (integrity checksum)  (actual data)
(Magic)  (Seq#)   (Length)
```

**Total Packet Size**: 41 + 100 = 141 bytes

---

## Control Message Protocol

### Message Types

```
VALUE  NAME         SENDER  RECEIVER  PAYLOAD     PURPOSE
─────────────────────────────────────────────────────────────
0x01   INIT         CLIENT  SERVER    (empty)     Open channel
0x02   KEEPALIVE    EITHER  EITHER    (empty)     Keep alive
0x03   START        CLIENT  SERVER    (empty)     Begin transmission
0x04   STOP         EITHER  EITHER    (empty)     End session
0x05   NUMPACK      BOTH    BOTH      4-byte int  Fragment count
0x06   ACK          CLIENT  SERVER    4-byte int  Confirm receipt (seq#)
0x07   NACK         CLIENT  SERVER    4-byte int  Lost packet (seq#)
```

### Message Format

```
┌─────┬──────────────────┐
│ Type│ Optional Payload │
│(1B) │ (variable size)  │
└─────┴──────────────────┘

Example 1 - INIT (empty):
┌─────┐
│ 0x01│
└─────┘

Example 2 - ACK for fragment 5:
┌─────┬────────────┐
│ 0x06│ 0x00000005 │
└─────┴────────────┘
(ACK) (Sequence #5)

Example 3 - NUMPACK response (10 fragments):
┌─────┬────────────┐
│ 0x05│ 0x0000000A │
└─────┴────────────┘
(NUMPACK) (Count: 10)
```

---

## Communication Flow - Detailed Sequence

### Successful Transfer Sequence

```
TIMESTAMP  ACTOR   ACTION                        DETAILS
──────────────────────────────────────────────────────────────────
T+0.0s    CLIENT  Connect to server            TCP handshake
T+0.1s    CLIENT  Send INIT                    0x01 (empty)
T+0.1s    SERVER  Receive INIT                 Channel opened
T+0.2s    CLIENT  Send NUMPACK                 0x05 (empty)
T+0.2s    SERVER  Send NUMPACK reply           0x05 + 0x00000010 (16 fragments)
T+0.3s    CLIENT  Receive NUMPACK              Count = 16
T+0.3s    CLIENT  Send START                   0x03 (empty)
T+0.3s    SERVER  Receive START                Begin transmission
T+0.3s    SERVER  Send FRAGMENT[0]             Header + 1024 bytes
T+0.35s   CLIENT  Receive FRAGMENT[0]          Verify SHA-256
T+0.35s   CLIENT  Send ACK                     0x06 + 0x00000000
T+0.35s   SERVER  Receive ACK[0]               Log received
T+0.35s   SERVER  Send FRAGMENT[1]             Header + 1024 bytes
T+0.40s   CLIENT  Receive FRAGMENT[1]          Verify SHA-256
T+0.40s   CLIENT  Send ACK                     0x06 + 0x00000001
...       ...     (repeat for remaining)       ...
T+5.5s    SERVER  Send FRAGMENT[15]            Last fragment
T+5.55s   CLIENT  Receive FRAGMENT[15]         Verify SHA-256
T+5.55s   CLIENT  Send ACK                     0x06 + 0x0000000F
T+5.55s   SERVER  Receive ACK[15]              All received
T+5.6s    CLIENT  Reconstruct payload          Concatenate all fragments
T+5.6s    CLIENT  Save received_payload.bin    Write to disk
T+5.6s    CLIENT  Send STOP                    0x04 (empty)
T+5.6s    SERVER  Receive STOP                 End session
T+5.65s   SERVER  Send STOP ACK                0x04 (empty)
T+5.65s   CLIENT  Receive STOP ACK             Connection closed
```

### Handling Packet Loss (NACK)

```
SCENARIO: Fragment 5 is corrupted (bad checksum)

TIMESTAMP  ACTOR   ACTION                        DETAILS
──────────────────────────────────────────────────────────────────
T+2.4s    CLIENT  Receive FRAGMENT[5]          Checksum FAILS
T+2.4s    CLIENT  Send NACK                    0x07 + 0x00000005
T+2.4s    SERVER  Receive NACK[5]              Resend request noted
T+2.45s   SERVER  Send FRAGMENT[5] again       Header + 1024 bytes (retry)
T+2.5s    CLIENT  Receive FRAGMENT[5] (retry)  Checksum PASSES ✓
T+2.5s    CLIENT  Send ACK                     0x06 + 0x00000005
T+2.55s   SERVER  Receive ACK[5]               Continue with next
```

---

## Class Hierarchy & Method Flow

### Server Components

```
┌─────────────────────────────────────────┐
│  MalwareFragmentationServer             │
│  ─────────────────────────────           │
│  - payload: PayloadComponent            │
│  - segment: SegmentComponent            │
│  - control: ControlComponent            │
│  - sessions: Dict[session_id, state]    │
│                                         │
│  Methods:                               │
│  • run()                                │
│  • handle_client(socket, addr)          │
│  • send_fragments(socket, session_id)   │
│  • resend_fragment(socket, session_id)  │
└────────────────────────┬────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Payload      │  │ Segment      │  │ Control      │
│ Component    │  │ Component    │  │ Component    │
├──────────────┤  ├──────────────┤  ├──────────────┤
│ load_binary()│  │ create_      │  │ start_       │
│ segment_     │  │ packet()     │  │ server()     │
│ binary()     │  │ verify_      │  │ accept_      │
│ get_fragment │  │ packet()     │  │ connection() │
│ ()           │  │              │  │ send_packet()│
└──────────────┘  └──────────────┘  │ receive_     │
                                     │ message()    │
                                     └──────────────┘
```

### Client Components

```
┌──────────────────────────────────────┐
│  MalwareFragmentationClient          │
│  ──────────────────────────           │
│  - control: ClientControl            │
│  - reception: PacketReception        │
│  - total_fragments: int              │
│                                      │
│  Methods:                            │
│  • run()                             │
│  • request_packet_count()            │
│  • receive_fragments()               │
│  • send_ack/nack()                   │
└────────────────┬─────────────────────┘
                 │
        ┌────────┴─────────┐
        │                  │
        ▼                  ▼
┌────────────────┐  ┌──────────────────┐
│ Client Control │  │ Packet Reception │
│ Component      │  │ Component        │
├────────────────┤  ├──────────────────┤
│ connect()      │  │ verify_          │
│ send_message() │  │ integrity()      │
│ receive_       │  │ store_fragment() │
│ message()      │  │ reconstruct_     │
│ receive_       │  │ payload()        │
│ packet()       │  │ get_missing_     │
│ close()        │  │ fragments()      │
└────────────────┘  └──────────────────┘
```

---

## State Machine - Server

```
                    ┌───────────────────┐
                    │   LISTEN          │
                    │ (Waiting for      │
                    │  connections)     │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │ CLIENT CONNECTED  │
                    │ (Accept socket)   │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │ INIT RECEIVED     │
                    │ (Channel ready)   │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │ START RECEIVED    │
                    │ (Begin sending)   │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
    ┌──────────────>│ SENDING FRAGMENT  │◄────────────┐
    │               │ (Transmit packet) │             │
    │               └─────────┬─────────┘             │
    │                         │                       │
    │          ┌──────────────┴──────────────┐        │
    │          │                             │        │
    │    ┌─────▼────┐              ┌────────▼─┐      │
    │    │ ACK RCV   │              │ NACK RCV │      │
    │    │ (Continue)│              │ (Resend) │      │
    │    └───────────┘              └──────────┘      │
    │          │                         │             │
    └──────────┘◄────────────┬──────────┘              │
                              │                       │
    ┌─────────────────────────▼──────────────────────┐
    │ All fragments sent? AND last ACK received?     │
    │ (Check sent_packets == acked_packets)          │
    └──────────────┬─────────────────────────────────┘
                   │
                   │ YES
        ┌──────────▼──────────┐
        │ STOP/SESSION CLOSE  │
        │ (Cleanup)           │
        └─────────────────────┘
```

### State Machine - Client

```
┌────────────────────────┐
│ START                  │
│ (Initialization)       │
└────────┬───────────────┘
         │
┌────────▼───────────────┐
│ CONNECTING            │
│ (TCP handshake)       │
└────────┬───────────────┘
         │
┌────────▼───────────────┐
│ SEND INIT             │
│ (Open channel)        │
└────────┬───────────────┘
         │
┌────────▼───────────────┐
│ GET NUMPACK           │
│ (Query fragment count)│
└────────┬───────────────┘
         │
┌────────▼───────────────┐
│ SEND START            │
│ (Begin reception)     │
└────────┬───────────────┘
         │
    ┌────▼────────────────────────┐
    │                             │
    │ For each fragment:          │
    │ 1. Receive packet           │
    │ 2. Verify checksum          │
    │ 3. Send ACK or NACK         │
    │ 4. Store or request retry   │
    │                             │
    └────┬───────────────────┬────┘
         │ All received?     │
         │ YES               │ NO (NACK sent)
         │                   └─────────┐
    ┌────▼───────────────┐            │
    │ RECONSTRUCT       │◄───────────┘
    │ Concatenate all   │
    │ fragments         │
    └────┬───────────────┘
         │
    ┌────▼───────────────┐
    │ SEND STOP         │
    │ (End session)     │
    └────┬───────────────┘
         │
    ┌────▼───────────────┐
    │ CLOSE              │
    │ (TCP close)        │
    └────────────────────┘
```

---

## Threading Model - Server

```
┌─────────────────────────────────────────┐
│         Main Server Thread              │
│  ┌─────────────────────────────────┐   │
│  │ while True:                     │   │
│  │   accept_connection()           │   │
│  │   spawn_handler_thread()        │   │
│  └─────────────────────────────────┘   │
└──────────┬──────────────────────────────┘
           │
    ┌──────┴──────┬──────────┬──────────┐
    │             │          │          │
    ▼             ▼          ▼          ▼
┌────────┐   ┌────────┐ ┌────────┐ ┌────────┐
│Handler │   │Handler │ │Handler │ │Handler │
│Thread1 │   │Thread2 │ │Thread3 │ │Thread4 │
│        │   │        │ │        │ │        │
│Session │   │Session │ │Session │ │Session │
│Client1 │   │Client2 │ │Client3 │ │Client4 │
│        │   │        │ │        │ │        │
│ACK     │   │ACK     │ │ACK     │ │ACK     │
│Track   │   │Track   │ │Track   │ │Track   │
└────────┘   └────────┘ └────────┘ └────────┘
```

Each client connection is handled in a separate daemon thread, allowing:
- Multiple simultaneous clients
- Independent session tracking
- No blocking on network I/O

---

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Load binary | O(n) | n = file size |
| Segment binary | O(n) | Linear scan, split into chunks |
| Create packet | O(n) | n = fragment size (SHA-256 hash) |
| Receive packet | O(n) | n = fragment size |
| Verify checksum | O(n) | n = fragment size (SHA-256) |
| Reconstruct | O(n) | n = total payload size |

### Space Complexity

| Component | Space | Notes |
|-----------|-------|-------|
| Server fragments | O(n) | n = payload size (held in memory) |
| Client cache | O(n) | n = total payload size (being reconstructed) |
| Per-session | O(m) | m = metadata per session |

### Network Transfer Breakdown

For 10 MB file with 1024-byte fragments:

```
Total fragments: 10,240
Total packets: 10,240
Packet overhead: 41 bytes each
Header data: 41 * 10,240 = 419,840 bytes (~0.4% overhead)
Control messages: ~100 bytes total
Total network traffic: ~10.4 MB
Efficiency: 96% (10 MB / 10.4 MB)
```

---

## Error Handling Strategy

```
┌─────────────────────┐
│ Packet Received     │
└────────┬────────────┘
         │
    ┌────▼────────────────┐
    │ Checksum Valid?     │
    └────┬──────────┬─────┘
         │ NO       │ YES
         │          │
    ┌────▼────┐ ┌──▼──────────────┐
    │ Send    │ │ Fragment Valid   │
    │ NACK    │ │ Store fragment   │
    │ Seq#    │ │ Send ACK Seq#    │
    └─────────┘ └──────────────────┘
         │            │
    ┌────▼────────────▼────┐
    │ Track receipt status │
    │ Check for missing    │
    │ fragments            │
    └─────────────────────┘
```

### Network Failure Scenarios

**Scenario 1: Packet Loss**
- Client receives nothing
- Timeout triggers → request retransmission
- Handled via NACK

**Scenario 2: Packet Corruption**
- Checksum mismatch detected
- Send NACK → Server retransmits
- Up to client to retry

**Scenario 3: Connection Drop**
- Socket exception caught
- Session cleaned up
- Client reconnects (re-implements in production)

**Scenario 4: Out-of-Order Reception**
- Sequence numbers handle ordering
- Stored by sequence in dictionary
- Reconstructed in correct order

---

## Code Flow - Key Methods

### Server: send_fragments()

```python
for seq_num, fragment in enumerate(fragments):
    ├─ Create packet
    │  ├─ Calculate SHA-256(fragment)
    │  ├─ Create FragmentPacket
    │  │  ├─ magic_byte: 0xAF
    │  │  ├─ sequence_number: seq_num
    │  │  ├─ payload_length: len(fragment)
    │  │  ├─ checksum: SHA-256 hash
    │  │  └─ payload_bytes: fragment
    │  └─ Return: FragmentPacket
    │
    ├─ Send packet
    │  ├─ packet.to_bytes()
    │  ├─ socket.sendall(data)
    │  └─ Log transmission
    │
    ├─ Track sent
    │  ├─ sessions[id]['sent_packets'].add(seq_num)
    │  └─ Increment counter
    │
    └─ Sleep 10ms (simulate network)
```

### Client: receive_fragments()

```python
while True:
    ├─ Receive packet
    │  ├─ socket.recv(header) → 41 bytes
    │  ├─ Parse payload_length from header
    │  ├─ socket.recv(payload) → payload_length bytes
    │  └─ FragmentPacket.from_bytes(header + payload)
    │
    ├─ Verify integrity
    │  ├─ calculated = SHA-256(packet.payload_bytes)
    │  ├─ valid = (calculated == packet.checksum)
    │  └─ Log result
    │
    ├─ If valid:
    │  ├─ Store in received_fragments[seq_num]
    │  ├─ Send ACK(seq_num)
    │  └─ Log storage
    │
    ├─ If invalid:
    │  ├─ Add to missing_fragments
    │  ├─ Send NACK(seq_num)
    │  └─ Log failure
    │
    └─ All received? → Reconstruct
```

---

This architecture demonstrates **defense evasion through fragmentation** while maintaining **reliable delivery through protocol design**.

