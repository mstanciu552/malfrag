#!/usr/bin/env python3
"""
Malware Fragmentation and Delivery System - SERVER
Educational Implementation for Network Security Project
Mihai-Sorin Stanciu - College Project

Server Components:
1. Payload: Loads binary in memory and segments it
2. Segment: Adds custom header to encrypted data chunks
3. Control: Sends/receives and processes control messages
"""

import socket
import hashlib
import struct
import os
import sys
import time
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Optional
import threading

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
            self.checksum,
        )
        packet += self.payload_bytes
        return packet

    @staticmethod
    def from_bytes(data: bytes) -> 'FragmentPacket':
        """Deserialize packet from bytes"""
        if len(data) < 41:  # Minimum header size
            raise ValueError("Packet too small")
        
        magic_byte = data[0]
        sequence_number = struct.unpack('!I', data[1:5])[0]
        payload_length = struct.unpack('!I', data[5:9])[0]
        checksum = data[9:41]
        payload_bytes = data[41:]
        
        return FragmentPacket(
            magic_byte=magic_byte,
            sequence_number=sequence_number,
            payload_length=payload_length,
            checksum=checksum,
            payload_bytes=payload_bytes
        )


class PayloadComponent:
    """Handles loading and segmentation of binary payload"""
    
    def __init__(self, binary_path: str, fragment_size: int = 1024):
        self.binary_path = binary_path
        self.fragment_size = fragment_size
        self.payload_data = None
        self.fragments = []
        
    def load_binary(self) -> bool:
        """Load binary file into memory"""
        try:
            with open(self.binary_path, 'rb') as f:
                self.payload_data = f.read()
            print(f"[SERVER] Loaded binary: {len(self.payload_data)} bytes")
            return True
        except FileNotFoundError:
            print(f"[SERVER ERROR] Binary file not found: {self.binary_path}")
            return False
    
    def segment_binary(self) -> List[bytes]:
        """Segment binary into chunks of fragment_size"""
        if self.payload_data is None:
            print("[SERVER ERROR] Binary not loaded")
            return []
        
        self.fragments = []
        for i in range(0, len(self.payload_data), self.fragment_size):
            fragment = self.payload_data[i:i + self.fragment_size]
            self.fragments.append(fragment)
        
        print(f"[SERVER] Segmented binary into {len(self.fragments)} fragments")
        return self.fragments
    
    def get_fragment_count(self) -> int:
        """Get total number of fragments"""
        return len(self.fragments)
    
    def get_fragment(self, sequence_num: int) -> Optional[bytes]:
        """Get specific fragment by sequence number"""
        if 0 <= sequence_num < len(self.fragments):
            return self.fragments[sequence_num]
        return None


class SegmentComponent:
    """Adds custom headers and checksums to fragments"""
    
    @staticmethod
    def calculate_checksum(data: bytes) -> bytes:
        """Calculate SHA-256 checksum of data"""
        return hashlib.sha256(data).digest()
    
    @staticmethod
    def create_packet(sequence_number: int, payload_bytes: bytes) -> FragmentPacket:
        """Create a fragment packet with header and checksum"""
        checksum = SegmentComponent.calculate_checksum(payload_bytes)
        
        packet = FragmentPacket(
            magic_byte=0xAF,
            sequence_number=sequence_number,
            payload_length=len(payload_bytes),
            checksum=checksum,
            payload_bytes=payload_bytes
        )
        return packet
    
    @staticmethod
    def verify_packet(packet: FragmentPacket) -> bool:
        """Verify packet integrity using checksum"""
        calculated_checksum = SegmentComponent.calculate_checksum(packet.payload_bytes)
        return calculated_checksum == packet.checksum


class ControlComponent:
    """Manages control messages and client-server communication"""
    
    def __init__(self, host: str = 'localhost', port: int = 5555):
        self.host = host
        self.port = port
        self.server_socket = None
        self.client_connections = {}
        self.running = False
        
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
    
    def start_server(self) -> bool:
        """Start listening for client connections"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            print(f"[SERVER] Listening on {self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"[SERVER ERROR] Failed to start server: {e}")
            return False
    
    def accept_connection(self):
        """Accept incoming client connection"""
        try:
            client_socket, addr = self.server_socket.accept()
            print(f"[SERVER] Client connected: {addr}")
            return client_socket, addr
        except Exception as e:
            print(f"[SERVER ERROR] Failed to accept connection: {e}")
            return None, None
    
    def send_message(self, sock: socket.socket, msg_type: ControlMessageType, 
                    data: Optional[bytes] = None) -> bool:
        """Send control message to client"""
        try:
            message = self.pack_control_message(msg_type, data)
            sock.sendall(message)
            return True
        except Exception as e:
            print(f"[SERVER ERROR] Failed to send message: {e}")
            return False
    
    def send_packet(self, sock: socket.socket, packet: FragmentPacket) -> bool:
        """Send fragment packet to client"""
        try:
            data = packet.to_bytes()
            sock.sendall(data)
            return True
        except Exception as e:
            print(f"[SERVER ERROR] Failed to send packet: {e}")
            return False
    
    def receive_message(self, sock: socket.socket, timeout: int = 10) -> Optional[tuple]:
        """Receive and parse control message from client"""
        try:
            sock.settimeout(timeout)
            data = sock.recv(1024)
            if data:
                return self.unpack_control_message(data)
            return None, None
        except socket.timeout:
            print("[SERVER] Receive timeout")
            return None, None
        except Exception as e:
            print(f"[SERVER ERROR] Failed to receive message: {e}")
            return None, None
    
    def stop_server(self):
        """Stop server and close connections"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        print("[SERVER] Server stopped")


class MalwareFragmentationServer:
    """Main server orchestrating payload delivery"""
    
    def __init__(self, binary_path: str, host: str = 'localhost', 
                 port: int = 5555, fragment_size: int = 1024):
        self.payload = PayloadComponent(binary_path, fragment_size)
        self.segment = SegmentComponent()
        self.control = ControlComponent(host, port)
        
        # Session tracking per client
        self.sessions = {}
        
    def handle_client(self, client_socket: socket.socket, client_addr: tuple):
        """Handle individual client session"""
        session_id = f"{client_addr[0]}:{client_addr[1]}"
        self.sessions[session_id] = {
            'socket': client_socket,
            'state': 'INIT',
            'sent_packets': set(),
            'acked_packets': set(),
            'nacked_packets': set(),
        }
        
        print(f"[SESSION] Starting session: {session_id}")
        
        try:
            while True:
                # Receive control message
                msg_type, msg_data = self.control.receive_message(client_socket)
                
                if msg_type is None:
                    break
                
                print(f"[SESSION {session_id}] Received: {msg_type.name}")
                
                # Process control messages
                if msg_type == ControlMessageType.INIT:
                    self.sessions[session_id]['state'] = 'READY'
                    print(f"[SESSION {session_id}] Channel opened")
                
                elif msg_type == ControlMessageType.KEEPALIVE:
                    self.control.send_message(client_socket, ControlMessageType.KEEPALIVE)
                    print(f"[SESSION {session_id}] Keepalive acknowledged")
                
                elif msg_type == ControlMessageType.START:
                    self.send_fragments(client_socket, session_id)
                
                elif msg_type == ControlMessageType.NUMPACK:
                    # Send number of packets
                    num_packets = self.payload.get_fragment_count()
                    data = struct.pack('!I', num_packets)
                    self.control.send_message(client_socket, ControlMessageType.NUMPACK, data)
                    print(f"[SESSION {session_id}] Sent packet count: {num_packets}")
                
                elif msg_type == ControlMessageType.ACK:
                    if msg_data and len(msg_data) >= 4:
                        seq_num = struct.unpack('!I', msg_data[:4])[0]
                        self.sessions[session_id]['acked_packets'].add(seq_num)
                        print(f"[SESSION {session_id}] ACK received for packet {seq_num}")
                
                elif msg_type == ControlMessageType.NACK:
                    if msg_data and len(msg_data) >= 4:
                        seq_num = struct.unpack('!I', msg_data[:4])[0]
                        self.sessions[session_id]['nacked_packets'].add(seq_num)
                        print(f"[SESSION {session_id}] NACK received for packet {seq_num}")
                        # Resend the packet
                        self.resend_fragment(client_socket, session_id, seq_num)
                
                elif msg_type == ControlMessageType.STOP:
                    print(f"[SESSION {session_id}] Client completed transfer")
                    self.control.send_message(client_socket, ControlMessageType.STOP)
                    break
        
        except Exception as e:
            print(f"[SESSION ERROR {session_id}] {e}")
        
        finally:
            client_socket.close()
            del self.sessions[session_id]
            print(f"[SESSION] Closed: {session_id}")
    
    def send_fragments(self, client_socket: socket.socket, session_id: str):
        """Send all fragments to client"""
        fragments = self.payload.fragments
        
        for seq_num, fragment in enumerate(fragments):
            # Create and send packet
            packet = self.segment.create_packet(seq_num, fragment)
            self.control.send_packet(client_socket, packet)
            
            self.sessions[session_id]['sent_packets'].add(seq_num)
            print(f"[SESSION {session_id}] Sent fragment {seq_num + 1}/{len(fragments)}")
            
            print("SERVER SHA256 seq", seq_num, hashlib.sha256(fragment).hexdigest()) ## DEBUG

            # Small delay to simulate realistic network conditions
            time.sleep(0.01)
        
        print(f"[SESSION {session_id}] All fragments sent")
    
    def resend_fragment(self, client_socket: socket.socket, session_id: str, seq_num: int):
        """Resend a specific fragment"""
        fragment = self.payload.get_fragment(seq_num)
        if fragment:
            packet = self.segment.create_packet(seq_num, fragment)
            self.control.send_packet(client_socket, packet)
            print(f"[SESSION {session_id}] Resent fragment {seq_num}")
    
    def run(self):
        """Main server loop"""
        # Load and segment binary
        if not self.payload.load_binary():
            return
        
        if not self.payload.segment_binary():
            return
        
        # Start control server
        if not self.control.start_server():
            return
        
        try:
            while True:
                client_socket, client_addr = self.control.accept_connection()
                if client_socket:
                    # Handle client in separate thread
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_addr),
                        daemon=True
                    )
                    client_thread.start()
        
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")
        
        finally:
            self.control.stop_server()


if __name__ == "__main__":
    # Create test binary file if it doesn't exist
    test_binary_path = "payload.bin"
    if not os.path.exists(test_binary_path):
        print(f"[SETUP] Creating test binary file: {test_binary_path}")
        with open(test_binary_path, 'wb') as f:
            # Create a 10KB test binary (for educational purposes)
            f.write(os.urandom(10240))
    
    # Start server
    server = MalwareFragmentationServer(
        binary_path=test_binary_path,
        host='localhost',
        port=5555,
        fragment_size=1024
    )
    
    print("=" * 70)
    print("Malware Fragmentation and Delivery System - SERVER")
    print("=" * 70)
    print()
    
    server.run()
