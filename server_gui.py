"""
Distributed Chat Application - Server Module with GUI
Modern GUI interface for server management
"""

import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import os
import struct
import json
from datetime import datetime

class ChatServerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🖥️ Distributed Chat Server")
        self.root.geometry("1000x750")
        self.root.configure(bg='#f5f6fa')
        
        
        self.colors = {
            'primary': '#3498db',
            'success': '#27ae60',
            'danger': '#e74c3c',
            'warning': '#f39c12',
            'purple': '#9b59b6',
            'dark': '#2c3e50',
            'light': '#ecf0f1',
            'white': '#ffffff',
            'bg': '#f5f6fa'
        }
        
      
        self.server_socket = None
        self.clients = {}
        self.lock = threading.Lock()
        self.running = False
        self.server_thread = None
        self.host = 'localhost'
        self.port = 8888
        
       
        self.stats = {
            'total_connections': 0,
            'total_messages': 0,
            'total_files': 0,
            'start_time': None
        }
        
        self.setup_ui()
        self.center_window()
        
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        """Setup the user interface"""
       
        header_frame = tk.Frame(self.root, bg=self.colors['dark'], pady=15)
        header_frame.pack(fill=tk.X)
        
        title_label = tk.Label(header_frame, text="🖥️ Distributed Chat Server", 
                              bg=self.colors['dark'], fg='white', 
                              font=('Segoe UI', 18, 'bold'))
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="Server Management & Monitoring", 
                                 bg=self.colors['dark'], fg='#bdc3c7', 
                                 font=('Segoe UI', 10))
        subtitle_label.pack()
        
        
        controls_frame = tk.Frame(self.root, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        controls_frame.pack(fill=tk.X, padx=10, pady=10)
        
        controls_inner = tk.Frame(controls_frame, bg=self.colors['white'], pady=10)
        controls_inner.pack(fill=tk.X, padx=15)
        
  
        tk.Label(controls_inner, text="🌐 Host:", bg=self.colors['white'], 
                fg=self.colors['dark'], font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.host_entry = tk.Entry(controls_inner, width=18, font=('Segoe UI', 10),
                                   relief=tk.SOLID, bd=1, highlightthickness=1,
                                   highlightbackground='#ddd', highlightcolor=self.colors['primary'])
        self.host_entry.insert(0, "localhost")
        self.host_entry.grid(row=0, column=1, padx=5, pady=5)
        
       
        tk.Label(controls_inner, text="🔌 Port:", bg=self.colors['white'], 
                fg=self.colors['dark'], font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, padx=5, pady=5, sticky='w')
        self.port_entry = tk.Entry(controls_inner, width=12, font=('Segoe UI', 10),
                                   relief=tk.SOLID, bd=1, highlightthickness=1,
                                   highlightbackground='#ddd', highlightcolor=self.colors['primary'])
        self.port_entry.insert(0, "8888")
        self.port_entry.grid(row=0, column=3, padx=5, pady=5)
        
       
        button_frame = tk.Frame(controls_frame, bg=self.colors['white'])
        button_frame.pack(pady=10)
        
        self.start_button = tk.Button(button_frame, text="▶️ Start Server", command=self.start_server,
                                      bg=self.colors['success'], fg='white', 
                                      font=('Segoe UI', 11, 'bold'), width=14, height=1,
                                      relief=tk.FLAT, cursor='hand2', activebackground='#229954')
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="⏹️ Stop Server", command=self.stop_server,
                                     bg=self.colors['danger'], fg='white', 
                                     font=('Segoe UI', 11, 'bold'), width=14, height=1,
                                     relief=tk.FLAT, cursor='hand2', state=tk.DISABLED,
                                     activebackground='#c0392b')
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        clear_log_button = tk.Button(button_frame, text="🗑️ Clear Log", command=self.clear_log,
                                     bg=self.colors['warning'], fg='white', 
                                     font=('Segoe UI', 10), width=12, height=1,
                                     relief=tk.FLAT, cursor='hand2')
        clear_log_button.pack(side=tk.LEFT, padx=5)
        
        
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        
        left_frame = tk.Frame(main_frame, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        log_header = tk.Frame(left_frame, bg=self.colors['primary'], pady=5)
        log_header.pack(fill=tk.X)
        tk.Label(log_header, text="📋 Activity Log", bg=self.colors['primary'], 
                fg='white', font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=10)
        
        self.activity_log = scrolledtext.ScrolledText(left_frame, wrap=tk.WORD, 
                                                   font=('Consolas', 9),
                                                   bg='#1e1e1e', fg='#d4d4d4', 
                                                   relief=tk.FLAT, bd=0,
                                                   padx=10, pady=10,
                                                   state=tk.DISABLED)
        self.activity_log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        
        self.activity_log.tag_config('info', foreground='#4ec9b0')
        self.activity_log.tag_config('success', foreground='#4ec9b0')
        self.activity_log.tag_config('error', foreground='#f48771')
        self.activity_log.tag_config('warning', foreground='#dcdcaa')
        self.activity_log.tag_config('message', foreground='#ce9178')
        self.activity_log.tag_config('file', foreground='#c586c0')
        self.activity_log.tag_config('connection', foreground='#569cd6')
        
       
        right_frame = tk.Frame(main_frame, bg=self.colors['white'], relief=tk.RAISED, bd=1, width=300)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        right_frame.pack_propagate(False)
        
        
        clients_header = tk.Frame(right_frame, bg=self.colors['purple'], pady=5)
        clients_header.pack(fill=tk.X)
        tk.Label(clients_header, text="👥 Connected Clients", bg=self.colors['purple'], 
                fg='white', font=('Segoe UI', 11, 'bold')).pack(side=tk.LEFT, padx=10)
        
        self.client_count_label = tk.Label(clients_header, text="0", bg=self.colors['purple'], 
                                          fg='white', font=('Segoe UI', 11, 'bold'))
        self.client_count_label.pack(side=tk.RIGHT, padx=10)
        
        
        clients_list_frame = tk.Frame(right_frame, bg=self.colors['white'])
        clients_list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.clients_listbox = tk.Listbox(clients_list_frame, font=('Segoe UI', 10),
                                         bg='white', fg=self.colors['dark'],
                                         relief=tk.FLAT, bd=1, selectbackground=self.colors['primary'])
        clients_scrollbar = tk.Scrollbar(clients_list_frame, orient=tk.VERTICAL, 
                                        command=self.clients_listbox.yview)
        self.clients_listbox.config(yscrollcommand=clients_scrollbar.set)
        self.clients_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        clients_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
       
        stats_header = tk.Frame(right_frame, bg=self.colors['dark'], pady=5)
        stats_header.pack(fill=tk.X, pady=(10, 0))
        tk.Label(stats_header, text="📊 Statistics", bg=self.colors['dark'], 
                fg='white', font=('Segoe UI', 11, 'bold')).pack(padx=10)
        
        stats_content = tk.Frame(right_frame, bg=self.colors['white'], pady=10)
        stats_content.pack(fill=tk.X, padx=10, pady=5)
        
        self.stats_labels = {}
        stats_items = [
            ('total_connections', '🔗 Total Connections'),
            ('total_messages', '💬 Total Messages'),
            ('total_files', '📁 Total Files'),
            ('uptime', '⏱️ Uptime')
        ]
        
        for i, (key, label) in enumerate(stats_items):
            frame = tk.Frame(stats_content, bg=self.colors['white'])
            frame.pack(fill=tk.X, pady=3)
            tk.Label(frame, text=label, bg=self.colors['white'], 
                    fg=self.colors['dark'], font=('Segoe UI', 9)).pack(side=tk.LEFT)
            value_label = tk.Label(frame, text="0", bg=self.colors['white'], 
                                  fg=self.colors['primary'], font=('Segoe UI', 9, 'bold'))
            value_label.pack(side=tk.RIGHT)
            self.stats_labels[key] = value_label
        
       
        status_frame = tk.Frame(self.root, bg=self.colors['dark'], height=35)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        self.status_indicator = tk.Label(status_frame, text="●", fg='#e74c3c', 
                                        bg=self.colors['dark'], font=('Arial', 14, 'bold'))
        self.status_indicator.pack(side=tk.LEFT, padx=15)
        
        self.status_label = tk.Label(status_frame, text="Server stopped", 
                                    bg=self.colors['dark'], fg='white',
                                    font=('Segoe UI', 10), anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=5)
        
   
        if not os.path.exists('server_files'):
            os.makedirs('server_files')
        
        self.log_message("Server GUI initialized. Ready to start server.", 'info')
    
    def format_file_size(self, size):
        """Format file size in human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def log_message(self, message, tag='info'):
        """Add a message to the activity log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.activity_log.config(state=tk.NORMAL)
        self.activity_log.insert(tk.END, f"[{timestamp}] {message}\n", tag)
        self.activity_log.config(state=tk.DISABLED)
        self.activity_log.see(tk.END)
    
    def clear_log(self):
        """Clear the activity log"""
        self.activity_log.config(state=tk.NORMAL)
        self.activity_log.delete(1.0, tk.END)
        self.activity_log.config(state=tk.DISABLED)
        self.log_message("Log cleared.", 'info')
    
    def update_client_list(self):
        """Update the connected clients list"""
        self.clients_listbox.delete(0, tk.END)
        with self.lock:
            for client_info in self.clients.values():
                username = client_info['username']
                address = client_info['address']
                self.clients_listbox.insert(tk.END, f"{username} ({address[0]})")
            self.client_count_label.config(text=str(len(self.clients)))
    
    def update_statistics(self):
        """Update statistics display"""
        self.stats_labels['total_connections'].config(text=str(self.stats['total_connections']))
        self.stats_labels['total_messages'].config(text=str(self.stats['total_messages']))
        self.stats_labels['total_files'].config(text=str(self.stats['total_files']))
        
        if self.stats['start_time']:
            uptime = datetime.now() - self.stats['start_time']
            hours, remainder = divmod(int(uptime.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            uptime_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            self.stats_labels['uptime'].config(text=uptime_str)
        
        
        if self.running:
            self.root.after(1000, self.update_statistics)
    
    def start_server(self):
        """Start the server"""
        try:
            self.host = self.host_entry.get().strip() or 'localhost'
            self.port = int(self.port_entry.get().strip() or '8888')
        except ValueError:
            messagebox.showerror("❌ Error", "Invalid port number. Please enter a valid port.")
            return
        
        if self.running:
            messagebox.showwarning("⚠️ Warning", "Server is already running!")
            return
        
     
        self.host_entry.config(state=tk.DISABLED)
        self.port_entry.config(state=tk.DISABLED)
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        
        self.server_thread = threading.Thread(target=self.run_server, daemon=True)
        self.server_thread.start()
    
    def run_server(self):
        """Run the server (called in separate thread)"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            self.stats['start_time'] = datetime.now()
            
            self.root.after(0, lambda: self.status_label.config(
                text=f"Server running on {self.host}:{self.port}", fg='white'))
            self.root.after(0, lambda: self.status_indicator.config(fg='#27ae60'))
            self.root.after(0, lambda: self.log_message(
                f"✅ Server started successfully on {self.host}:{self.port}", 'success'))
            self.root.after(0, lambda: self.log_message(
                "⏳ Waiting for clients to connect...", 'info'))
            
            self.update_statistics()
            
            while self.running:
                try:
                    client_socket, address = self.server_socket.accept()
                    self.root.after(0, lambda addr=address: self.log_message(
                        f"🔗 New connection from {addr[0]}:{addr[1]}", 'connection'))
                    
              
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address),
                        daemon=True
                    )
                    client_thread.start()
                    
                except OSError:
                    if self.running:
                        break
                    
        except OSError as e:
            if e.errno == 10048:  
                self.root.after(0, lambda: messagebox.showerror(
                    "❌ Error", f"Port {self.port} is already in use!\nPlease choose a different port."))
                self.root.after(0, lambda: self.log_message(
                    f"❌ Port {self.port} is already in use!", 'error'))
            else:
                self.root.after(0, lambda: self.log_message(f"❌ Server error: {e}", 'error'))
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"❌ Server error: {e}", 'error'))
        finally:
            self.stop_server_internal()
    
    def handle_client(self, client_socket, address):
        """Handle communication with a single client"""
        username = None
        
        try:
           
            username_data = client_socket.recv(1024).decode('utf-8')
            if not username_data:
                return
            
            username = username_data.strip()
            
           
            with self.lock:
                existing_usernames = [client['username'] for client in self.clients.values()]
                if username in existing_usernames:
                    client_socket.send("USERNAME_TAKEN".encode('utf-8'))
                    client_socket.close()
                    self.root.after(0, lambda: self.log_message(
                        f"⚠️ Username '{username}' already taken. Connection rejected.", 'warning'))
                    return
                else:
                    client_socket.send("USERNAME_OK".encode('utf-8'))
                    self.clients[client_socket] = {'username': username, 'address': address}
                    self.stats['total_connections'] += 1
            
           
            self.broadcast_message(f"{username} joined the chat", sender="SERVER")
            
            self.root.after(0, lambda: self.log_message(
                f"✅ {username} connected successfully!", 'success'))
            self.root.after(0, self.update_client_list)
            
          
            while self.running:
                try:
                 
                    msg_type = b''
                    while len(msg_type) < 4:
                        chunk = client_socket.recv(4 - len(msg_type))
                        if not chunk:
                            break
                        msg_type += chunk
                    
                    if len(msg_type) < 4:
                        break
                    
                    msg_type = msg_type.decode('utf-8')
                    
                    if msg_type == 'CHAT':
                 
                        message = client_socket.recv(4096).decode('utf-8')
                        if message:
                            self.broadcast_message(message, sender=username)
                            self.stats['total_messages'] += 1
                            self.root.after(0, lambda msg=message, user=username: self.log_message(
                                f"💬 [{user}]: {msg}", 'message'))
                    
                    elif msg_type == 'FILE':
                    
                        self.handle_file_transfer(client_socket, username)
                    
                    elif msg_type == 'GETF':
                       
                        self.handle_file_download(client_socket, username)
                    
                    elif msg_type == 'QUIT':
                        self.root.after(0, lambda: self.log_message(
                            f"👋 {username} requested to disconnect", 'info'))
                        break
                    
                except socket.error:
                    break
                    
        except Exception as e:
            self.root.after(0, lambda: self.log_message(
                f"❌ Error handling client {address}: {e}", 'error'))
        finally:
           
            if username:
                with self.lock:
                    if client_socket in self.clients:
                        del self.clients[client_socket]
                self.broadcast_message(f"{username} left the chat", sender="SERVER")
                self.root.after(0, lambda: self.log_message(
                    f"❌ {username} disconnected", 'warning'))
                self.root.after(0, self.update_client_list)
            client_socket.close()
    
    def handle_file_transfer(self, client_socket, sender_username):
        """Handle file transfer from client"""
        try:
            
            size_data = b''
            while len(size_data) < 4:
                chunk = client_socket.recv(4 - len(size_data))
                if not chunk:
                    break
                size_data += chunk
            
            if len(size_data) < 4:
                return
            
            metadata_size = struct.unpack('!I', size_data)[0]
            
           
            metadata_json = b''
            while len(metadata_json) < metadata_size:
                chunk = client_socket.recv(min(4096, metadata_size - len(metadata_json)))
                if not chunk:
                    break
                metadata_json += chunk
            
            if len(metadata_json) < metadata_size:
                return
            
            metadata = json.loads(metadata_json.decode('utf-8'))
            
            filename = metadata['filename']
            file_size = metadata['size']
            file_size_str = self.format_file_size(file_size)
            
            self.root.after(0, lambda: self.log_message(
                f"📁 Receiving file from {sender_username}...", 'file'))
            self.root.after(0, lambda: self.log_message(
                f"   📄 Filename: {filename} | Size: {file_size_str}", 'file'))
            
       
            if not os.path.exists('server_files'):
                os.makedirs('server_files')
            
           
            filepath = os.path.join('server_files', filename)
            
        
            original_filepath = filepath
            counter = 1
            while os.path.exists(filepath):
                name, ext = os.path.splitext(original_filepath)
                filepath = f"{name}_{counter}{ext}"
                counter += 1
            
            with open(filepath, 'wb') as f:
                remaining = file_size
                while remaining > 0:
                    chunk = client_socket.recv(min(4096, remaining))
                    if not chunk:
                        break
                    f.write(chunk)
                    remaining -= len(chunk)
            
          
            file_id = os.path.basename(filepath)  
            file_notification = {
                'type': 'FILE_NOTIFICATION',
                'sender': sender_username,
                'filename': os.path.basename(filepath),
                'size': file_size,
                'file_id': file_id  
            }
            self.broadcast_file_notification(file_notification, sender_username)
            self.stats['total_files'] += 1
            
            self.root.after(0, lambda: self.log_message(
                f"✅ File saved: {os.path.basename(filepath)}", 'success'))
            
        except Exception as e:
            self.root.after(0, lambda: self.log_message(
                f"❌ Error handling file transfer: {e}", 'error'))
    
    def handle_file_download(self, client_socket, username):
        """Handle file download request from client"""
        try:
          
            size_data = b''
            while len(size_data) < 4:
                chunk = client_socket.recv(4 - len(size_data))
                if not chunk:
                    raise Exception("Connection lost while receiving request size")
                size_data += chunk
            
            request_size = struct.unpack('!I', size_data)[0]
            
          
            request_json = b''
            while len(request_json) < request_size:
                chunk = client_socket.recv(min(4096, request_size - len(request_json)))
                if not chunk:
                    raise Exception("Connection lost while receiving request")
                request_json += chunk
            
            request = json.loads(request_json.decode('utf-8'))
            
            file_id = request.get('file_id') or request.get('filename')
            filename = request.get('filename', file_id)
        
            filepath = os.path.join('server_files', filename)
            
         
            if not os.path.exists(filepath):
                
                if file_id and file_id != filename:
                    filepath = os.path.join('server_files', file_id)
                
                if not os.path.exists(filepath):
                    
                    response = {
                        'status': 'ERROR',
                        'message': f'File "{filename}" not found on server'
                    }
                    response_json = json.dumps(response).encode('utf-8')
                    client_socket.send(struct.pack('!I', len(response_json)))
                    client_socket.send(response_json)
                    self.root.after(0, lambda: self.log_message(
                        f"⚠️ {username} requested file '{filename}' - not found", 'warning'))
                    return
            
           
            file_size = os.path.getsize(filepath)
            response = {
                'status': 'OK',
                'filename': os.path.basename(filepath),
                'size': file_size
            }
            response_json = json.dumps(response).encode('utf-8')
            client_socket.send(struct.pack('!I', len(response_json)))
            client_socket.send(response_json)
            
            file_size_str = self.format_file_size(file_size)
            self.root.after(0, lambda: self.log_message(
                f"📥 {username} downloading: {os.path.basename(filepath)} ({file_size_str})", 'connection'))
            
            
            with open(filepath, 'rb') as f:
                remaining = file_size
                while remaining > 0:
                    chunk = f.read(4096)
                    if not chunk:
                        break
                    client_socket.send(chunk)
                    remaining -= len(chunk)
            
            self.root.after(0, lambda: self.log_message(
                f"✅ File sent to {username} successfully", 'success'))
            
        except Exception as e:
            self.root.after(0, lambda: self.log_message(
                f"❌ Error handling file download: {e}", 'error'))
    
    def broadcast_message(self, message, sender="SERVER"):
        """Broadcast message to all connected clients"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {sender}: {message}"
        
        with self.lock:
            disconnected_clients = []
            for client_socket in list(self.clients.keys()):
                try:
                    client_socket.send("CHAT".encode('utf-8'))
                    client_socket.send(formatted_message.encode('utf-8'))
                except socket.error:
                    disconnected_clients.append(client_socket)
            
            
            for client in disconnected_clients:
                if client in self.clients:
                    username = self.clients[client]['username']
                    del self.clients[client]
                    self.root.after(0, lambda u=username: self.log_message(
                        f"⚠️ {u} disconnected unexpectedly", 'warning'))
                    self.root.after(0, self.update_client_list)
    
    def broadcast_file_notification(self, file_info, sender_username):
        """Broadcast file notification to all clients"""
        with self.lock:
            disconnected_clients = []
            for client_socket in list(self.clients.keys()):
                try:
                    client_socket.send("FILE".encode('utf-8'))
                    
                    notification_json = json.dumps(file_info).encode('utf-8')
                    client_socket.send(struct.pack('!I', len(notification_json)))
                    client_socket.send(notification_json)
                except socket.error:
                    disconnected_clients.append(client_socket)
            
        
            for client in disconnected_clients:
                if client in self.clients:
                    username = self.clients[client]['username']
                    del self.clients[client]
                    self.root.after(0, lambda u=username: self.log_message(
                        f"⚠️ {u} disconnected unexpectedly", 'warning'))
                    self.root.after(0, self.update_client_list)
    
    def stop_server(self):
        """Stop the server"""
        if not self.running:
            return
        
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        self.stop_server_internal()
    
    def stop_server_internal(self):
        """Internal method to stop server and update UI"""
        self.running = False
        
        
        with self.lock:
            for client_socket in list(self.clients.keys()):
                try:
                    client_socket.close()
                except:
                    pass
            self.clients.clear()
     
        self.host_entry.config(state=tk.NORMAL)
        self.port_entry.config(state=tk.NORMAL)
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Server stopped", fg='white')
        self.status_indicator.config(fg='#e74c3c')
        self.client_count_label.config(text="0")
        self.clients_listbox.delete(0, tk.END)
        
        self.log_message("🛑 Server stopped", 'warning')
    
    def on_closing(self):
        """Handle window closing"""
        if self.running:
            self.stop_server()
        self.root.destroy()

def main():
    root = tk.Tk()
    server = ChatServerGUI(root)
    root.protocol("WM_DELETE_WINDOW", server.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()

