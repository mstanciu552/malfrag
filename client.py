#!/usr/bin/env python3
"""
Malware Fragmentation and Delivery System - CLIENT
Educational Implementation for Network Security Project
Mihai-Sorin Stanciu - College Project

Client Responsibilities:
- Initiate connection with control messages (INIT, START, STOP)
- Receive fragmented packets with custom headers
- Verify packet integrity using SHA-256 checksums
- Send ACK/NACK for received packets
- Reconstruct complete binary from fragments
"""

import socket
import hashlib
import struct
import os
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict
import time


class ControlMessageType(Enum):
    """Enumeration of control message types"""
    INIT = 0x01
    KEEPALIVE = 0x02
    START = 0x03
    STOP = 0x04
    NUMPACK = 0x05
    ACK = 0x06
    NACK = 0x07


@dataclass
class FragmentPacket:
    """Represents a fragmented payload packet"""
    magic_byte: int = 0xAF  # Magic byte identifying fractionated payload
    sequence_number: int = 0
    payload_length: int = 0
    checksum: bytes = b""
    payload_bytes: bytes = b""

    def to_bytes(self) -> bytes:
        """Serialize packet to bytes"""
        # Format: magic_byte (1) + sequence (4) + length (4) + checksum (32) + payload
        packet = struct.pack(
            '!BII32s',
            self.magic_byte,
            self.sequence_number,
            self.payload_length,
            self.checksum
        )
        packet += self.payload_bytes
        return packet

    @staticmethod
    def from_bytes(data: bytes) -> 'FragmentPacket':
        """Deserialize packet from bytes"""
        if len(data) < 41:  # Minimum header size
            raise ValueError("Packet too small")
        
        magic_byte, sequence_number, payload_length, checksum = struct.unpack(
            "!BII32s", data[:41]
        )
        payload_bytes = data[41:]

        return FragmentPacket(
            magic_byte=magic_byte,
            sequence_number=sequence_number,
            payload_length=payload_length,
            checksum=checksum,
            payload_bytes=payload_bytes,
        )


class PacketReceptionComponent:
    """Handles reception and verification of fragments"""
    
    def __init__(self):
        self.received_fragments = {}
        self.missing_fragments = set()
        
    @staticmethod
    def verify_integrity(packet: FragmentPacket) -> bool:
        """Verify packet integrity using SHA-256 checksum"""
        calculated_checksum = hashlib.sha256(packet.payload_bytes).digest()
        is_valid = calculated_checksum == packet.checksum
        
        status = "✓ VALID" if is_valid else "✗ INVALID"
        print(f"  [INTEGRITY CHECK {status}] Seq {packet.sequence_number}")
        print("CLIENT SHA256 seq", packet.sequence_number, hashlib.sha256(packet.payload_bytes).hexdigest()) ## DEBUG
        print("CLIENT checksum hex", packet.checksum.hex())
        
        return is_valid
    
    def store_fragment(self, packet: FragmentPacket) -> bool:
        """Store fragment if integrity check passes"""
        if not self.verify_integrity(packet):
            print(f"  [FRAGMENT REJECTED] Seq {packet.sequence_number}")
            self.missing_fragments.add(packet.sequence_number)
            return False
        
        self.received_fragments[packet.sequence_number] = packet.payload_bytes
        if packet.sequence_number in self.missing_fragments:
            self.missing_fragments.discard(packet.sequence_number)
        
        print(f"  [FRAGMENT STORED] Seq {packet.sequence_number}, "
              f"Size: {packet.payload_length} bytes")
        return True
    
    def get_missing_fragments(self) -> set:
        """Get set of missing fragment sequence numbers"""
        return self.missing_fragments.copy()
    
    def get_received_count(self) -> int:
        """Get count of received fragments"""
        return len(self.received_fragments)
    
    def reconstruct_payload(self, expected_total: int) -> Optional[bytes]:
        """Reconstruct complete payload from received fragments"""
        if len(self.received_fragments) != expected_total:
            print(f"[RECONSTRUCTION ERROR] Expected {expected_total} fragments, "
                  f"received {len(self.received_fragments)}")
            return None
        
        # Sort by sequence number and concatenate
        payload = b""
        for i in range(expected_total):
            if i not in self.received_fragments:
                print(f"[RECONSTRUCTION ERROR] Missing fragment {i}")
                return None
            payload += self.received_fragments[i]
        
        print(f"[PAYLOAD RECONSTRUCTED] Total size: {len(payload)} bytes")
        return payload


class ClientControlComponent:
    """Manages control messages for client"""
    
    def __init__(self, host: str = 'localhost', port: int = 5555):
        self.host = host
        self.port = port
        self.socket = None
        
    def pack_control_message(self, msg_type: ControlMessageType, 
                            data: Optional[bytes] = None) -> bytes:
        """Pack control message into bytes"""
        message = struct.pack('!B', msg_type.value)
        if data:
            message += data
        return message
    
    def unpack_control_message(self, data: bytes) -> tuple:
        """Unpack control message from bytes"""
        if len(data) < 1:
            return None, None
        msg_type = ControlMessageType(data[0])
        msg_data = data[1:] if len(data) > 1 else None
        return msg_type, msg_data
    
    def connect(self) -> bool:
        """Connect to server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            print(f"[CLIENT] Connected to {self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"[CLIENT ERROR] Failed to connect: {e}")
            return False
    
    def send_message(self, msg_type: ControlMessageType, 
                    data: Optional[bytes] = None) -> bool:
        """Send control message to server"""
        try:
            message = self.pack_control_message(msg_type, data)
            self.socket.sendall(message)
            print(f"[CLIENT SENT] {msg_type.name}")
            return True
        except Exception as e:
            print(f"[CLIENT ERROR] Failed to send message: {e}")
            return False
    
    def receive_message(self, timeout: int = 10) -> Optional[tuple]:
        """Receive control message from server"""
        try:
            self.socket.settimeout(timeout)
            data = self.socket.recv(1024)
            if data:
                msg_type, msg_data = self.unpack_control_message(data)
                print(f"[CLIENT RECEIVED] {msg_type.name}")
                return msg_type, msg_data
            return None, None
        except socket.timeout:
            print("[CLIENT] Receive timeout")
            return None, None
        except Exception as e:
            print(f"[CLIENT ERROR] Failed to receive message: {e}")
            return None, None
    
    def receive_packet(self, timeout: int = 10) -> Optional[FragmentPacket]:
        """Receive fragment packet from server"""
        try:
            self.socket.settimeout(timeout)

            # Receive exactly 41 bytes of header
            header_data = b""
            while len(header_data) < 41:
                chunk = self.socket.recv(41 - len(header_data))
                if not chunk:
                    break
                header_data += chunk

            if len(header_data) < 41:
                print("[CLIENT ERROR] Incomplete header")
                return None

            # Parse payload length from header (bytes 5–9)
            _, _, payload_length = struct.unpack("!BII", header_data[:9])

            # Receive exactly payload_length bytes
            payload_data = b""
            while len(payload_data) < payload_length:
                chunk = self.socket.recv(min(4096, payload_length - len(payload_data)))
                if not chunk:
                    break
                payload_data += chunk

            if len(payload_data) != payload_length:
                print(
                    f"[CLIENT ERROR] Expected {payload_length} bytes, got {len(payload_data)}"
                )
                return None

            full_data = header_data + payload_data
            return FragmentPacket.from_bytes(full_data)

        except socket.timeout:
            print("[CLIENT] Receive timeout")
            return None
        except Exception as e:
            print(f"[CLIENT ERROR] Failed to receive packet: {e}")
            return None
    
    def close(self):
        """Close connection"""
        if self.socket:
            self.socket.close()
        print("[CLIENT] Connection closed")


class MalwareFragmentationClient:
    """Main client for receiving fragmented payload"""
    
    def __init__(self, host: str = 'localhost', port: int = 5555):
        self.control = ClientControlComponent(host, port)
        self.reception = PacketReceptionComponent()
        self.total_fragments = 0
        
    def request_packet_count(self) -> int:
        """Request number of fragments from server"""
        if not self.control.send_message(ControlMessageType.NUMPACK):
            return 0
        
        msg_type, msg_data = self.control.receive_message()
        if msg_type == ControlMessageType.NUMPACK and msg_data and len(msg_data) >= 4:
            count = struct.unpack('!I', msg_data[:4])[0]
            print(f"[CLIENT] Server will send {count} fragments")
            return count
        
        return 0
    
    def send_ack(self, sequence_num: int) -> bool:
        """Send ACK for received fragment"""
        data = struct.pack('!I', sequence_num)
        return self.control.send_message(ControlMessageType.ACK, data)
    
    def send_nack(self, sequence_num: int) -> bool:
        """Send NACK for corrupted fragment"""
        data = struct.pack('!I', sequence_num)
        return self.control.send_message(ControlMessageType.NACK, data)
    
    def receive_fragments(self):
        """Receive all fragments from server"""
        print("\n[CLIENT] Starting fragment reception...")
        
        fragment_num = 0
        while True:
            packet = self.control.receive_packet()
            if packet is None:
                break
            
            fragment_num += 1
            print(f"\n[PACKET {fragment_num}] Received fragment")
            print(f"  Magic byte: 0x{packet.magic_byte:02X}")
            print(f"  Sequence: {packet.sequence_number}")
            print(f"  Length: {packet.payload_length}")
            
            # Verify and store fragment
            if self.reception.store_fragment(packet):
                self.send_ack(packet.sequence_number)
            else:
                self.send_nack(packet.sequence_number)
        
        print(f"\n[CLIENT] Reception complete. Received {self.reception.get_received_count()} fragments")
    
    def run(self):
        """Main client execution flow"""
        print("=" * 70)
        print("Malware Fragmentation and Delivery System - CLIENT")
        print("=" * 70)
        print()
        
        try:
            # Step 1: Connect to server
            if not self.control.connect():
                return
            
            # Step 2: Send INIT message
            if not self.control.send_message(ControlMessageType.INIT):
                return
            
            time.sleep(0.5)
            
            # Step 3: Request fragment count
            self.total_fragments = self.request_packet_count()
            if self.total_fragments == 0:
                print("[CLIENT ERROR] Failed to get fragment count")
                return
            
            time.sleep(0.5)
            
            # Step 4: Request start of transmission
            if not self.control.send_message(ControlMessageType.START):
                return
            
            time.sleep(0.5)
            
            # Step 5: Receive fragments
            self.receive_fragments()
            
            # Step 6: Verify all fragments received
            missing = self.reception.get_missing_fragments()
            if missing:
                print(f"\n[CLIENT] Missing fragments: {missing}")
                print("[CLIENT] Requesting retransmission...")
                # Could implement retry logic here
            else:
                print("\n[CLIENT] All fragments received successfully!")
            
            # Step 7: Reconstruct payload
            payload = self.reception.reconstruct_payload(self.total_fragments)
            if payload:
                output_file = "received_payload.bin"
                with open(output_file, 'wb') as f:
                    f.write(payload)
                print(f"[CLIENT] Payload saved to: {output_file}")
            
            # Step 8: Send STOP message
            self.control.send_message(ControlMessageType.STOP)
            
        except KeyboardInterrupt:
            print("\n[CLIENT] Interrupted by user")
        except Exception as e:
            print(f"[CLIENT ERROR] Unexpected error: {e}")
        finally:
            self.control.close()


if __name__ == "__main__":
    import sys
    
    host = sys.argv[1] if len(sys.argv) > 1 else 'localhost'
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 5555
    
    client = MalwareFragmentationClient(host=host, port=port)
    client.run()
