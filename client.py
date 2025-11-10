"""
Distributed Chat Application - Client Module with GUI
Provides user interface for chatting and file sharing
"""

import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox, simpledialog, ttk
import struct
import json
import os
import subprocess
import platform
import logging
from datetime import datetime

class ChatClient:
    def __init__(self, root):
        self.root = root
        self.root.title("💬 Distributed Chat Application")
        self.root.geometry("900x700")
        self.root.configure(bg='#f5f6fa')
        
       
        self.setup_logging()
        
       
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
        
        self.client_socket = None
        self.username = None
        self.connected = False
        self.receive_thread = None
        self.file_transfer_in_progress = False
        self.download_in_progress = False 
        self.socket_lock = threading.Lock()  
        
        self.setup_ui()
        self.center_window()
    
    def setup_logging(self):
        """Setup logging for client operations"""
        
        if not os.path.exists('client_logs'):
            os.makedirs('client_logs')
        
        
        log_filename = os.path.join('client_logs', f'client_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
        
       
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename, encoding='utf-8'),
                logging.StreamHandler()  
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("=" * 60)
        self.logger.info("Client Application Started")
        self.logger.info(f"Log file: {log_filename}")
        self.logger.info("=" * 60)
        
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
        
        title_label = tk.Label(header_frame, text="💬 Distributed Chat Application", 
                              bg=self.colors['dark'], fg='white', 
                              font=('Segoe UI', 16, 'bold'))
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="Real-time messaging and file sharing", 
                                 bg=self.colors['dark'], fg='#bdc3c7', 
                                 font=('Segoe UI', 9))
        subtitle_label.pack()
        
     
        connection_frame = tk.Frame(self.root, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        connection_frame.pack(fill=tk.X, padx=10, pady=10)
        
       
        controls_inner = tk.Frame(connection_frame, bg=self.colors['white'], pady=10)
        controls_inner.pack(fill=tk.X, padx=15)
        
        
        tk.Label(controls_inner, text="👤 Username:", bg=self.colors['white'], 
                fg=self.colors['dark'], font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.username_entry = tk.Entry(controls_inner, width=18, font=('Segoe UI', 10),
                                      relief=tk.SOLID, bd=1, highlightthickness=1,
                                      highlightbackground='#ddd', highlightcolor=self.colors['primary'])
        self.username_entry.grid(row=0, column=1, padx=5, pady=5)
        
       
        tk.Label(controls_inner, text="🌐 Host:", bg=self.colors['white'], 
                fg=self.colors['dark'], font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, padx=5, pady=5, sticky='w')
        self.host_entry = tk.Entry(controls_inner, width=15, font=('Segoe UI', 10),
                                  relief=tk.SOLID, bd=1, highlightthickness=1,
                                  highlightbackground='#ddd', highlightcolor=self.colors['primary'])
        self.host_entry.insert(0, "localhost")
        self.host_entry.grid(row=0, column=3, padx=5, pady=5)
        
       
        tk.Label(controls_inner, text="🔌 Port:", bg=self.colors['white'], 
                fg=self.colors['dark'], font=('Segoe UI', 10, 'bold')).grid(row=0, column=4, padx=5, pady=5, sticky='w')
        self.port_entry = tk.Entry(controls_inner, width=10, font=('Segoe UI', 10),
                                   relief=tk.SOLID, bd=1, highlightthickness=1,
                                   highlightbackground='#ddd', highlightcolor=self.colors['primary'])
        self.port_entry.insert(0, "8888")
        self.port_entry.grid(row=0, column=5, padx=5, pady=5)
        
       
        button_frame = tk.Frame(connection_frame, bg=self.colors['white'])
        button_frame.pack(pady=10)
        
        self.connect_button = tk.Button(button_frame, text="🔗 Connect", command=self.connect_to_server, 
                                       bg=self.colors['success'], fg='white', 
                                       font=('Segoe UI', 10, 'bold'), width=12, height=1,
                                       relief=tk.FLAT, cursor='hand2', activebackground='#229954')
        self.connect_button.pack(side=tk.LEFT, padx=5)
        
        self.disconnect_button = tk.Button(button_frame, text="❌ Disconnect", command=self.disconnect_from_server,
                                          bg=self.colors['danger'], fg='white', 
                                          font=('Segoe UI', 10, 'bold'), width=12, height=1,
                                          relief=tk.FLAT, cursor='hand2', state=tk.DISABLED,
                                          activebackground='#c0392b')
        self.disconnect_button.pack(side=tk.LEFT, padx=5)
        
        
        chat_container = tk.Frame(self.root, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        chat_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        chat_header = tk.Frame(chat_container, bg=self.colors['primary'], pady=5)
        chat_header.pack(fill=tk.X)
        tk.Label(chat_header, text="💭 Chat Messages", bg=self.colors['primary'], 
                fg='white', font=('Segoe UI', 11, 'bold')).pack(side=tk.LEFT, padx=10)
        
        
        header_upload_button = tk.Button(chat_header, text="📁 Upload File", command=self.send_file,
                                       bg='#8e44ad', fg='white', font=('Segoe UI', 9, 'bold'),
                                       relief=tk.FLAT, cursor='hand2', padx=8, state=tk.DISABLED)
        header_upload_button.pack(side=tk.RIGHT, padx=5)
        
        self.header_upload_button = header_upload_button
        
        clear_button = tk.Button(chat_header, text="🗑️ Clear", command=self.clear_chat,
                                bg='#2980b9', fg='white', font=('Segoe UI', 8),
                                relief=tk.FLAT, cursor='hand2', padx=5)
        clear_button.pack(side=tk.RIGHT, padx=5)
        
        self.chat_display = scrolledtext.ScrolledText(chat_container, wrap=tk.WORD, 
                                                      font=('Segoe UI', 10),
                                                      bg='#ffffff', fg='#2c3e50', 
                                                      relief=tk.FLAT, bd=0,
                                                      padx=10, pady=10,
                                                      state=tk.DISABLED)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        
        self.chat_display.tag_config('system', foreground='#7f8c8d', font=('Segoe UI', 9, 'italic'))
        self.chat_display.tag_config('server', foreground='#e67e22', font=('Segoe UI', 9, 'bold'))
        self.chat_display.tag_config('user', foreground='#3498db', font=('Segoe UI', 10))
        self.chat_display.tag_config('timestamp', foreground='#95a5a6', font=('Segoe UI', 8))
        self.chat_display.tag_config('file', foreground='#9b59b6', font=('Segoe UI', 9))
    
        message_frame = tk.Frame(self.root, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        message_frame.pack(fill=tk.X, padx=10, pady=5)
        
        input_inner = tk.Frame(message_frame, bg=self.colors['white'], pady=10)
        input_inner.pack(fill=tk.X, padx=10)
        
        tk.Label(input_inner, text="✍️ Type your message:", bg=self.colors['white'], 
                fg=self.colors['dark'], font=('Segoe UI', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        
     
        self.send_file_button = tk.Button(input_inner, text="📁 Upload", command=self.send_file,
                                         bg=self.colors['purple'], fg='white', 
                                         font=('Segoe UI', 10, 'bold'), width=12,
                                         relief=tk.FLAT, cursor='hand2', state=tk.DISABLED,
                                         activebackground='#8e44ad')
        self.send_file_button.pack(side=tk.LEFT, padx=5)
        
        self.message_entry = tk.Entry(input_inner, font=('Segoe UI', 10),
                                      relief=tk.SOLID, bd=1, highlightthickness=1,
                                      highlightbackground='#ddd', highlightcolor=self.colors['primary'])
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, ipady=5)
        self.message_entry.bind('<Return>', lambda e: self.send_message())
        
        self.send_button = tk.Button(input_inner, text="📤 Send", command=self.send_message,
                                    bg=self.colors['primary'], fg='white', 
                                    font=('Segoe UI', 10, 'bold'), width=10,
                                    relief=tk.FLAT, cursor='hand2', state=tk.DISABLED,
                                    activebackground='#2980b9')
        self.send_button.pack(side=tk.LEFT, padx=5)
        
        
        file_frame = tk.Frame(self.root, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        file_frame.pack(fill=tk.X, padx=10, pady=5)
        
        file_inner = tk.Frame(file_frame, bg=self.colors['white'], pady=8)
        file_inner.pack(fill=tk.X, padx=15)
        
        tk.Label(file_inner, text="📁 File Options:", bg=self.colors['white'], 
                fg=self.colors['dark'], font=('Segoe UI', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.download_file_button = tk.Button(file_inner, text="📥 View Shared Files", command=self.view_files,
                                             bg=self.colors['warning'], fg='white', 
                                             font=('Segoe UI', 9), width=16,
                                             relief=tk.FLAT, cursor='hand2',
                                             activebackground='#e67e22')
        self.download_file_button.pack(side=tk.LEFT, padx=5)
        
       
        self.progress_frame = tk.Frame(file_frame, bg=self.colors['white'])
        self.progress_frame.pack(fill=tk.X, padx=15, pady=5)
        self.progress_bar = ttk.Progressbar(self.progress_frame, mode='indeterminate', length=200)
        self.progress_label = tk.Label(self.progress_frame, text="", bg=self.colors['white'], 
                                      fg=self.colors['dark'], font=('Segoe UI', 8))
        self.progress_frame.pack_forget()
        
        
        status_frame = tk.Frame(self.root, bg=self.colors['dark'], height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        self.status_indicator = tk.Label(status_frame, text="●", fg='#e74c3c', 
                                        bg=self.colors['dark'], font=('Arial', 12, 'bold'))
        self.status_indicator.pack(side=tk.LEFT, padx=10)
        
        self.status_label = tk.Label(status_frame, text="Not connected", 
                                    bg=self.colors['dark'], fg='white',
                                    font=('Segoe UI', 9), anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=5)
        
       
        if not os.path.exists('client_files'):
            os.makedirs('client_files')
        
        
        self.display_welcome_message()
    
    def display_welcome_message(self):
        """Display welcome message in chat"""
        self.chat_display.config(state=tk.NORMAL)
        welcome = "=" * 60 + "\n"
        welcome += "  Welcome to Distributed Chat Application!\n"
        welcome += "  Connect to start chatting and sharing files.\n"
        welcome += "=" * 60 + "\n\n"
        self.chat_display.insert(tk.END, welcome, 'system')
        self.chat_display.config(state=tk.DISABLED)
    
    def clear_chat(self):
        """Clear the chat display"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.display_welcome_message()
    
    def format_file_size(self, size):
        """Format file size in human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def connect_to_server(self):
        """Connect to the chat server"""
        username = self.username_entry.get().strip()
        host = self.host_entry.get().strip()
        
        try:
            port = int(self.port_entry.get().strip())
        except ValueError:
            messagebox.showerror("❌ Error", "Invalid port number. Please enter a valid port.")
            return
        
        if not username:
            messagebox.showerror("❌ Error", "Please enter a username to connect.")
            return
        
        if len(username) < 3:
            messagebox.showerror("❌ Error", "Username must be at least 3 characters long.")
            return
        
        self.logger.info(f"Attempting to connect to server: {host}:{port} as {username}")
        

        self.status_label.config(text="Connecting...")
        self.status_indicator.config(fg='#f39c12')
        self.connect_button.config(state=tk.DISABLED)
        
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.settimeout(5)  
            self.client_socket.connect((host, port))
            self.logger.info(f"Socket connected to {host}:{port}")
            
            
            self.client_socket.send(username.encode('utf-8'))
            
            
            response = self.client_socket.recv(1024).decode('utf-8')
            
            if response == "USERNAME_TAKEN":
                self.logger.warning(f"Username '{username}' already taken")
                messagebox.showerror("❌ Username Taken", 
                                    f"The username '{username}' is already taken.\nPlease choose a different username.")
                self.client_socket.close()
                self.status_label.config(text="Not connected")
                self.status_indicator.config(fg='#e74c3c')
                self.connect_button.config(state=tk.NORMAL)
                return
            
            self.username = username
            self.connected = True
            
            
            self.client_socket.settimeout(1.0)  
            
            self.logger.info(f"✅ Successfully connected as {username} to {host}:{port}")
            
           
            self.username_entry.config(state=tk.DISABLED)
            self.host_entry.config(state=tk.DISABLED)
            self.port_entry.config(state=tk.DISABLED)
            self.connect_button.config(state=tk.DISABLED)
            self.disconnect_button.config(state=tk.NORMAL)
            self.send_button.config(state=tk.NORMAL)
            self.send_file_button.config(state=tk.NORMAL)
            self.header_upload_button.config(state=tk.NORMAL)
            self.status_label.config(text=f"Connected as {username} | Host: {host}:{port}", fg='white')
            self.status_indicator.config(fg='#27ae60')
        
            self.receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            self.receive_thread.start()
            self.logger.info("Message receiving thread started")
            
            self.display_message("System", f"✅ Successfully connected to server!", 'system')
            self.message_entry.focus()
            
        except socket.timeout:
            messagebox.showerror("❌ Connection Timeout", 
                               f"Could not connect to {host}:{port}\nPlease check if the server is running.")
            self.status_label.config(text="Not connected")
            self.status_indicator.config(fg='#e74c3c')
            self.connect_button.config(state=tk.NORMAL)
        except ConnectionRefusedError:
            messagebox.showerror("❌ Connection Refused", 
                               f"Could not connect to {host}:{port}\nPlease ensure the server is running.")
            self.status_label.config(text="Not connected")
            self.status_indicator.config(fg='#e74c3c')
            self.connect_button.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("❌ Connection Error", f"Failed to connect:\n{str(e)}")
            if self.client_socket:
                self.client_socket.close()
            self.status_label.config(text="Not connected")
            self.status_indicator.config(fg='#e74c3c')
            self.connect_button.config(state=tk.NORMAL)
    
    def disconnect_from_server(self):
        """Disconnect from the server"""
        if self.client_socket:
            try:
                self.logger.info("Sending disconnect request to server")
                self.client_socket.send("QUIT".encode('utf-8'))
                self.client_socket.close()
                self.logger.info("Socket closed")
            except Exception as e:
                self.logger.warning(f"Error during disconnect: {str(e)}")
        
        self.connected = False
        self.client_socket = None
        self.logger.info(f"Disconnected from server (username: {self.username})")
        
        
        self.username_entry.config(state=tk.NORMAL)
        self.host_entry.config(state=tk.NORMAL)
        self.port_entry.config(state=tk.NORMAL)
        self.connect_button.config(state=tk.NORMAL)
        self.disconnect_button.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)
        self.send_file_button.config(state=tk.DISABLED)
        self.header_upload_button.config(state=tk.DISABLED)
        self.status_label.config(text="Not connected", fg='white')
        self.status_indicator.config(fg='#e74c3c')
        
        self.display_message("System", "❌ Disconnected from server.", 'system')
    
    def send_message(self):
        """Send a chat message to the server"""
        if not self.connected:
            messagebox.showwarning("⚠️ Warning", "Not connected to server. Please connect first.")
            return
        
        message = self.message_entry.get().strip()
        if not message:
            return
        
        try:
            self.client_socket.send("CHAT".encode('utf-8'))
            self.client_socket.send(message.encode('utf-8'))
            self.message_entry.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("❌ Error", f"Failed to send message:\n{str(e)}")
            self.disconnect_from_server()
    
    def send_file(self):
        """Send a file to the server"""
        if not self.connected:
            messagebox.showwarning("⚠️ Warning", "Not connected to server. Please connect first.")
            return
        
        if self.file_transfer_in_progress:
            messagebox.showwarning("⚠️ Warning", "File transfer already in progress. Please wait.")
            return
        
        filepath = filedialog.askopenfilename(
            title="📤 Select File to Upload",
            filetypes=[("All Files", "*.*")]
        )
        if not filepath:
            self.logger.info("File upload cancelled by user")
            return
        
        try:
            filename = os.path.basename(filepath)
            file_size = os.path.getsize(filepath)
            self.logger.info(f"Starting file upload: {filename}")
            self.logger.info(f"   Source: {filepath}")
            self.logger.info(f"   Size: {file_size} bytes ({self.format_file_size(file_size)})")
            
           
            self.file_transfer_in_progress = True
            self.progress_frame.pack(fill=tk.X, padx=15, pady=5)
            self.progress_bar.start()
            self.progress_label.config(text=f"Uploading {filename}...")
            self.root.update()
            
           
            self.client_socket.send("FILE".encode('utf-8'))
            
           
            metadata = {
                'filename': filename,
                'size': file_size
            }
            metadata_json = json.dumps(metadata).encode('utf-8')
            self.client_socket.send(struct.pack('!I', len(metadata_json)))
            self.client_socket.send(metadata_json)
            
           
            with open(filepath, 'rb') as f:
                remaining = file_size
                chunk_size = 4096
                while remaining > 0:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    self.client_socket.send(chunk)
                    remaining -= len(chunk)
            
          
            self.progress_bar.stop()
            self.progress_frame.pack_forget()
            self.file_transfer_in_progress = False
            
            file_size_str = self.format_file_size(file_size)
            self.logger.info(f"✅ File uploaded successfully: {filename} ({file_size_str})")
            self.display_message("System", f"✅ File '{filename}' ({file_size_str}) uploaded successfully!", 'system')
            
        except Exception as e:
            self.logger.error(f"❌ File upload failed: {str(e)}")
            self.logger.error(f"   File: {filepath if 'filepath' in locals() else 'N/A'}")
            self.progress_bar.stop()
            self.progress_frame.pack_forget()
            self.file_transfer_in_progress = False
            messagebox.showerror("❌ Error", f"Failed to send file:\n{str(e)}")
    
    def view_files(self):
        """View available files on server"""
        server_files_dir = 'server_files'
        if not os.path.exists(server_files_dir):
            messagebox.showinfo("📁 Files", "No files have been shared yet.")
            return
        
        files = os.listdir(server_files_dir)
        if not files:
            messagebox.showinfo("📁 Files", "No files available.")
            return
        
       
        file_window = tk.Toplevel(self.root)
        file_window.title("📁 Shared Files")
        file_window.geometry("500x400")
        file_window.configure(bg='#f5f6fa')
        
        tk.Label(file_window, text="Available Files on Server:", 
                bg='#f5f6fa', fg='#2c3e50', 
                font=('Segoe UI', 12, 'bold')).pack(pady=10)
        
        file_list = scrolledtext.ScrolledText(file_window, wrap=tk.WORD, 
                                             font=('Segoe UI', 10),
                                             bg='white', fg='#2c3e50')
        file_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for i, filename in enumerate(files, 1):
            filepath = os.path.join(server_files_dir, filename)
            file_size = os.path.getsize(filepath)
            file_size_str = self.format_file_size(file_size)
            file_list.insert(tk.END, f"{i}. {filename} ({file_size_str})\n")
        
        file_list.config(state=tk.DISABLED)
    
    def receive_messages(self):
        """Receive messages from the server"""
        while self.connected:
            try:
                
                if self.download_in_progress:
                    import time
                    time.sleep(0.1) 
                    continue
                
                
                if not self.socket_lock.acquire(blocking=False):
                  
                    import time
                    time.sleep(0.1)
                    continue
                
                try:
                  
                    msg_type = b''
                    while len(msg_type) < 4:
                        chunk = self.client_socket.recv(4 - len(msg_type))
                        if not chunk:
                            break
                        msg_type += chunk
                finally:
                   
                    self.socket_lock.release()
                
                if len(msg_type) < 4:
                    continue 
                
                msg_type = msg_type.decode('utf-8')
                
                if msg_type == 'CHAT':
                  
                    message = self.client_socket.recv(4096).decode('utf-8')
                    if message:
                        
                        if message.startswith('[') and ']' in message:
                            parts = message.split('] ', 1)
                            if len(parts) == 2:
                                sender_part = parts[1].split(': ', 1)
                                if len(sender_part) == 2:
                                    sender = sender_part[0]
                                    msg_text = sender_part[1]
                                    if sender == "SERVER":
                                        self.display_message("", message, 'server')
                                    else:
                                        self.display_message("", message, 'user')
                                else:
                                    self.display_message("", message, 'user')
                            else:
                                self.display_message("", message, 'user')
                        else:
                            self.display_message("", message, 'user')
                
                elif msg_type == 'FILE':
                    
                    size_data = b''
                    while len(size_data) < 4:
                        chunk = self.client_socket.recv(4 - len(size_data))
                        if not chunk:
                            break
                        size_data += chunk
                    
                    if len(size_data) < 4:
                        break
                    
                    notification_size = struct.unpack('!I', size_data)[0]
                    
                   
                    notification_json = b''
                    while len(notification_json) < notification_size:
                        chunk = self.client_socket.recv(min(4096, notification_size - len(notification_json)))
                        if not chunk:
                            break
                        notification_json += chunk
                    
                    if len(notification_json) < notification_size:
                        break
                    
                    notification = json.loads(notification_json.decode('utf-8'))
                    
                    sender = notification.get('sender', 'Unknown')
                    filename = notification.get('filename', 'Unknown')
                    file_size = notification.get('size', 0)
                    file_id = notification.get('file_id', filename)  
                    
                    
                    self.display_file_message(sender, filename, file_size, file_id)
                
            except socket.timeout:
               
                continue
            except socket.error as e:
             
                if self.connected:
                    self.display_message("System", f"❌ Connection lost: {str(e)}", 'system')
                break
            except Exception as e:
               
                if self.connected:
                    self.display_message("System", f"❌ Error: {str(e)}", 'system')
                break
    
    def display_message(self, sender, message, tag='user'):
        """Display a message in the chat area"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"{message}\n", tag)
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def display_file_message(self, sender, filename, file_size, file_id):
        """Display a file as a downloadable item in chat (WhatsApp style)"""
        file_size_str = self.format_file_size(file_size)
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.chat_display.config(state=tk.NORMAL)
        
    
        start_pos = self.chat_display.index(tk.END + "-1c")
        self.chat_display.insert(tk.END, f"[{timestamp}] {sender} shared a file:\n", 'file')
        
        
        file_display = f"📁 {filename}\n"
        file_display += f"   Size: {file_size_str}\n"
        file_display += f"   [Click to Download]\n"
        
        self.chat_display.insert(tk.END, file_display, 'file')
        
    
        end_pos = self.chat_display.index(tk.END + "-1c")
        
      
        download_tag = f"download_{file_id}"
        self.chat_display.tag_config(download_tag, foreground='#3498db', underline=True, 
                                    font=('Segoe UI', 9, 'bold'))
        
        download_start = self.chat_display.search("Click to Download", start_pos, end_pos)
        if download_start:
            download_end = f"{download_start}+{len('Click to Download')}c"
            self.chat_display.tag_add(download_tag, download_start, download_end)
            self.chat_display.tag_bind(download_tag, "<Button-1>", 
                                     lambda e, fid=file_id, fname=filename: self.download_file_from_server(fid, fname))
            self.chat_display.tag_bind(download_tag, "<Enter>", 
                                     lambda e: self.chat_display.config(cursor="hand2"))
            self.chat_display.tag_bind(download_tag, "<Leave>", 
                                     lambda e: self.chat_display.config(cursor=""))
        
        self.chat_display.insert(tk.END, "\n", 'file')
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
        
     
        if not hasattr(self, 'available_files'):
            self.available_files = {}
        self.available_files[file_id] = {
            'filename': filename,
            'size': file_size,
            'sender': sender
        }
    
    def download_file_from_server(self, file_id, filename):
        """Download a file from the server"""
        if not self.connected:
            messagebox.showwarning("⚠️ Warning", "Not connected to server. Please connect first.")
            return
        
        
        file_ext = os.path.splitext(filename)[1].lower()
        filetypes = self.get_file_types(file_ext)
        
        
        save_path = filedialog.asksaveasfilename(
            title="💾 Save File As",
            initialfile=filename,
            defaultextension=file_ext if file_ext else "",
            filetypes=filetypes
        )
        
        if not save_path:
            self.logger.info(f"File download cancelled by user: {filename}")
            return
        
        self.logger.info(f"Starting file download: {filename}")
        self.logger.info(f"Save location: {save_path}")
        self.logger.info(f"File ID: {file_id}")
        
      
        self.download_in_progress = True
        self.logger.info("Download flag set to True - receive thread will skip reading")
        
      
        import time
        time.sleep(0.3)
        
      
        self.logger.info("Acquiring socket lock for entire download process...")
        
        lock_acquired = False
        for attempt in range(5):
            if self.socket_lock.acquire(timeout=0.5):
                lock_acquired = True
                self.logger.info(f"Socket lock acquired on attempt {attempt + 1}")
                break
            else:
                self.logger.warning(f"Lock acquisition attempt {attempt + 1} failed, retrying...")
                time.sleep(0.2)
        
        if not lock_acquired:
            self.logger.error("Failed to acquire socket lock after 5 attempts")
            self.download_in_progress = False
            raise Exception("Could not acquire socket lock. The receive thread may be blocking. Please try again.")
        
        try:
            self.logger.info("Socket lock acquired for download")
            
         
            self.client_socket.settimeout(None)
            
            
            self.logger.info("Sending GETF request to server")
            self.client_socket.send("GETF".encode('utf-8'))
            self.logger.info("GETF request sent successfully")
            
          
            file_request = json.dumps({'file_id': file_id, 'filename': filename}).encode('utf-8')
            self.logger.info(f"Sending file request: {len(file_request)} bytes")
            self.client_socket.send(struct.pack('!I', len(file_request)))
            self.client_socket.send(file_request)
            self.logger.info("File request sent, waiting for server response...")
            
            
            self.client_socket.settimeout(10)
            
            try:
                
                self.logger.info("Receiving response size (4 bytes)...")
                size_data = b''
                while len(size_data) < 4:
                    chunk = self.client_socket.recv(4 - len(size_data))
                    if not chunk:
                        raise Exception("Connection lost while receiving response size")
                    size_data += chunk
                
                response_size = struct.unpack('!I', size_data)[0]
                self.logger.info(f"Response size received: {response_size} bytes")
                
              
                self.logger.info("Receiving response JSON...")
                response_json = b''
                while len(response_json) < response_size:
                    chunk = self.client_socket.recv(min(4096, response_size - len(response_json)))
                    if not chunk:
                        raise Exception("Connection lost while receiving response")
                    response_json += chunk
                
                self.logger.info(f"Response JSON received: {len(response_json)} bytes")
                response = json.loads(response_json.decode('utf-8'))
                self.logger.info(f"Response parsed: {response}")
                
                if response.get('status') == 'ERROR':
                    error_msg = response.get('message', 'Unknown error')
                    self.logger.error(f"Server returned error: {error_msg}")
                    self.download_in_progress = False 
                    messagebox.showerror("❌ Error", f"File not found: {error_msg}")
                    return
                
                
                file_size = response.get('size', 0)
                self.logger.info(f"File size from server: {file_size} bytes ({self.format_file_size(file_size)})")
                
            finally:
               
                pass
            
           
            self.file_transfer_in_progress = True
            self.progress_frame.pack(fill=tk.X, padx=15, pady=5)
            self.progress_bar.start()
            self.progress_label.config(text=f"Downloading {filename}...")
            self.root.update()
            
           
            self.logger.info(f"Starting to receive file data: {file_size} bytes")
            bytes_received = 0
            last_log_time = datetime.now()
            
            with open(save_path, 'wb') as f:
                remaining = file_size
                while remaining > 0:
                    try:
                        chunk = self.client_socket.recv(min(4096, remaining))
                        
                        if not chunk:
                            self.logger.error("Received empty chunk, connection may be lost")
                            raise Exception("Connection lost while receiving file data")
                        
                        f.write(chunk)
                        bytes_received += len(chunk)
                        remaining -= len(chunk)
                        
                        
                        current_time = datetime.now()
                        if (current_time - last_log_time).total_seconds() >= 1.0:
                            percent = (bytes_received * 100) // file_size if file_size > 0 else 0
                            self.logger.info(f"Download progress: {bytes_received}/{file_size} bytes ({percent}%)")
                            last_log_time = current_time
                            
                    except socket.timeout:
                        self.logger.error("Timeout while receiving file data")
                        raise Exception("Timeout while receiving file data")
                    except Exception as e:
                        self.logger.error(f"Error receiving file chunk: {str(e)}")
                        raise
                
                
                self.logger.info("Flushing file buffer to disk...")
                f.flush()
                os.fsync(f.fileno())
                self.logger.info("File buffer flushed to disk")
            
            self.logger.info(f"File data received completely: {bytes_received}/{file_size} bytes")
            
           
            self.logger.info("Verifying file was saved correctly...")
            if not os.path.exists(save_path):
                self.logger.error(f"File does not exist after save: {save_path}")
                raise Exception("File was not saved. Please check folder permissions.")
            
            saved_file_size = os.path.getsize(save_path)
            self.logger.info(f"Saved file size: {saved_file_size} bytes")
            
            if saved_file_size != file_size:
                self.logger.error(f"File size mismatch! Expected: {file_size}, Got: {saved_file_size}")
                raise Exception(f"File size mismatch. Expected {file_size} bytes, got {saved_file_size} bytes.")
            
            self.logger.info(f"✅ File saved successfully: {save_path}")
            self.logger.info(f"   - Expected size: {file_size} bytes")
            self.logger.info(f"   - Actual size: {saved_file_size} bytes")
            self.logger.info(f"   - Match: {'YES' if saved_file_size == file_size else 'NO'}")
            
            
            self.progress_bar.stop()
            self.progress_frame.pack_forget()
            self.file_transfer_in_progress = False
            
            file_size_str = self.format_file_size(file_size)
            saved_filename = os.path.basename(save_path)
            saved_folder = os.path.dirname(save_path)
            
            self.display_message("System", 
                              f"✅ File '{saved_filename}' ({file_size_str}) downloaded successfully!", 
                              'system')
            
            
            success_msg = f"File downloaded successfully!\n\n"
            success_msg += f"Filename: {saved_filename}\n"
            success_msg += f"Size: {file_size_str}\n"
            success_msg += f"Location: {saved_folder}\n\n"
            success_msg += f"Full path:\n{save_path}"
            
            result = messagebox.askyesno("✅ Success", success_msg + "\n\nOpen folder?")
            if result:
               
                try:
                    if platform.system() == "Windows":
                        os.startfile(saved_folder)
                    elif platform.system() == "Darwin": 
                        subprocess.Popen(["open", saved_folder])
                    else:  
                        subprocess.Popen(["xdg-open", saved_folder])
                except Exception as e:
                   
                    pass
            
        except Exception as e:
            self.logger.error(f"❌ File download failed: {str(e)}")
            self.logger.error(f"   File: {filename}")
            self.logger.error(f"   Save path: {save_path if 'save_path' in locals() else 'N/A'}")
            self.progress_bar.stop()
            self.progress_frame.pack_forget()
            self.file_transfer_in_progress = False
            messagebox.showerror("❌ Error", f"Failed to download file:\n{str(e)}")
        finally:
           
            self.download_in_progress = False
            
            
            self.client_socket.settimeout(1.0)
            
            if self.socket_lock.locked():
                self.socket_lock.release()
                self.logger.info("Socket lock released")
            self.logger.info("Download flag reset, socket timeout restored")
    
    def get_file_types(self, file_ext):
        """Get appropriate file types for save dialog based on extension"""
        file_type_map = {
            '.pdf': [("PDF Files", "*.pdf"), ("All Files", "*.*")],
            '.doc': [("Word Documents", "*.doc"), ("All Files", "*.*")],
            '.docx': [("Word Documents", "*.docx"), ("All Files", "*.*")],
            '.txt': [("Text Files", "*.txt"), ("All Files", "*.*")],
            '.jpg': [("JPEG Images", "*.jpg"), ("All Files", "*.*")],
            '.jpeg': [("JPEG Images", "*.jpeg"), ("All Files", "*.*")],
            '.png': [("PNG Images", "*.png"), ("All Files", "*.*")],
            '.gif': [("GIF Images", "*.gif"), ("All Files", "*.*")],
            '.mp4': [("MP4 Videos", "*.mp4"), ("All Files", "*.*")],
            '.avi': [("AVI Videos", "*.avi"), ("All Files", "*.*")],
            '.zip': [("ZIP Archives", "*.zip"), ("All Files", "*.*")],
            '.rar': [("RAR Archives", "*.rar"), ("All Files", "*.*")],
            '.xlsx': [("Excel Files", "*.xlsx"), ("All Files", "*.*")],
            '.xls': [("Excel Files", "*.xls"), ("All Files", "*.*")],
            '.pptx': [("PowerPoint Files", "*.pptx"), ("All Files", "*.*")],
            '.ppt': [("PowerPoint Files", "*.ppt"), ("All Files", "*.*")],
        }
        
        if file_ext in file_type_map:
            return file_type_map[file_ext]
        else:
            
            ext_name = file_ext[1:].upper() + " Files" if file_ext else "All Files"
            return [(ext_name, f"*{file_ext}"), ("All Files", "*.*")] if file_ext else [("All Files", "*.*")]
    
    def on_closing(self):
        """Handle window closing"""
        if self.connected:
            self.disconnect_from_server()
        self.root.destroy()

def main():
    root = tk.Tk()
    client = ChatClient(root)
    root.protocol("WM_DELETE_WINDOW", client.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
