import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
import subprocess
import threading
import os
import queue
import hashlib
import shutil
import glob
import datetime

# Set the appearance mode and color theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CodeSignerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Unified Code-Signing Dashboard - by Joseph Lusoma")
        self.geometry("850x750")

        # Layout configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1)

        # File Selection Frame
        self.file_frame = ctk.CTkFrame(self)
        self.file_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        self.file_frame.grid_columnconfigure(1, weight=1)

        self.file_label = ctk.CTkLabel(self.file_frame, text="File to Sign:")
        self.file_label.grid(row=0, column=0, padx=10, pady=10)

        self.file_path_var = ctk.StringVar()
        self.file_entry = ctk.CTkEntry(self.file_frame, textvariable=self.file_path_var, state="readonly")
        self.file_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        self.browse_button = ctk.CTkButton(self.file_frame, text="Browse", command=self.browse_file)
        self.browse_button.grid(row=0, column=2, padx=10, pady=10)

        # SHA-256 Hash Display
        self.hash_label_title = ctk.CTkLabel(self.file_frame, text="SHA-256 Hash:", font=("Arial", 12, "bold"))
        self.hash_label_title.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="e")
        
        self.hash_var = ctk.StringVar(value="No file selected")
        self.hash_entry = ctk.CTkEntry(self.file_frame, textvariable=self.hash_var, state="readonly", font=("Consolas", 13), text_color="#00FF00")
        self.hash_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=(0, 10), sticky="ew")

        # Configuration Frame
        self.config_frame = ctk.CTkFrame(self)
        self.config_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.config_frame.grid_columnconfigure(1, weight=1)

        # Timestamp URL
        self.ts_label = ctk.CTkLabel(self.config_frame, text="Timestamp URL:")
        self.ts_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.ts_url_var = ctk.StringVar(value="http://timestamp.digicert.com")
        self.ts_entry = ctk.CTkEntry(self.config_frame, textvariable=self.ts_url_var)
        self.ts_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # Signer Path
        self.signer_path_label = ctk.CTkLabel(self.config_frame, text="Signer Path:")
        self.signer_path_label.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.signer_path_var = ctk.StringVar(value=r"C:\Program Files\Michael Morten Sonne\SignToolGUI\Tools\signtool.exe")
        self.signer_path_entry = ctk.CTkEntry(self.config_frame, textvariable=self.signer_path_var)
        self.signer_path_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        # Certificate Alias (Hidden by default)
        self.alias_label = ctk.CTkLabel(self.config_frame, text="Certificate Alias:")
        self.alias_var = ctk.StringVar()
        self.alias_entry = ctk.CTkEntry(self.config_frame, textvariable=self.alias_var)

        # Validation Frame
        self.validation_frame = ctk.CTkFrame(self)
        self.validation_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.validation_frame.grid_columnconfigure(1, weight=1)

        self.expected_hash_label = ctk.CTkLabel(self.validation_frame, text="Expected Hash:")
        self.expected_hash_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.expected_hash_var = ctk.StringVar()
        self.expected_hash_entry = ctk.CTkEntry(self.validation_frame, textvariable=self.expected_hash_var)
        self.expected_hash_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        self.verify_button = ctk.CTkButton(self.validation_frame, text="Verify App & Hash", command=self.start_verifying)
        self.verify_button.grid(row=0, column=2, padx=10, pady=10)
        
        self.verify_result_label = ctk.CTkLabel(self.validation_frame, text="Verification Result: Not verified", font=("Arial", 12, "bold"))
        self.verify_result_label.grid(row=1, column=0, columnspan=3, padx=10, pady=(0, 10))

        # Action Button Frame
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.grid(row=3, column=0, padx=20, pady=20)

        self.sign_button = ctk.CTkButton(self.action_frame, text="Sign Application", command=self.start_signing, font=("Arial", 16, "bold"), height=40, width=200)
        self.sign_button.pack()

        # Loading Spinner (Progressbar acting as a spinner)
        self.spinner = ctk.CTkProgressBar(self.action_frame, mode="indeterminate", width=200)

        # Console Output
        self.console_label = ctk.CTkLabel(self, text="Output Console:")
        self.console_label.grid(row=4, column=0, padx=20, pady=(10, 0), sticky="w")

        self.console_textbox = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.console_textbox.grid(row=5, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.console_textbox.configure(state="disabled")

        self.footer_label = ctk.CTkLabel(self, text="Developer: Joseph Lusoma", font=("Arial", 11, "italic"))
        self.footer_label.grid(row=6, column=0, pady=(0, 10))

        self.queue = queue.Queue()
        self.after(100, self.process_queue)

    def browse_file(self):
        filetypes = [("Executables & JARs", "*.exe *.jar"), ("Executables", "*.exe"), ("JAR Files", "*.jar"), ("All Files", "*.*")]
        filepath = filedialog.askopenfilename(title="Select file to sign", filetypes=filetypes)
        if filepath:
            self.file_path_var.set(filepath)
            
            # Calculate SHA-256
            self.hash_var.set("Calculating...")
            self.update_idletasks()
            try:
                with open(filepath, "rb") as f:
                    file_hash = hashlib.sha256()
                    while chunk := f.read(8192):
                        file_hash.update(chunk)
                self.hash_var.set(file_hash.hexdigest())
            except Exception as e:
                self.hash_var.set(f"Error calculating hash: {e}")

            if filepath.lower().endswith('.jar'):
                self.alias_label.grid(row=2, column=0, padx=10, pady=10, sticky="w")
                self.alias_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")
            else:
                self.alias_label.grid_forget()
                self.alias_entry.grid_forget()

    def append_console(self, text):
        self.console_textbox.configure(state="normal")
        self.console_textbox.insert(tk.END, text + "\n")
        self.console_textbox.see(tk.END)
        self.console_textbox.configure(state="disabled")

    def process_queue(self):
        try:
            while True:
                msg = self.queue.get_nowait()
                if msg == "FINISHED":
                    self.spinner.pack_forget()
                    self.sign_button.pack()
                    self.browse_button.configure(state="normal")
                    self.ts_entry.configure(state="normal")
                    self.signer_path_entry.configure(state="normal")
                    self.alias_entry.configure(state="normal")
                    self.append_console("--- SIGNING PROCESS COMPLETED ---")
                elif msg.startswith("[HASH] "):
                    new_hash = msg[7:]
                    self.hash_var.set(new_hash)
                    self.append_console(f"New SHA-256 Hash: {new_hash}")
                elif msg.startswith("[UPDATE_PATH] "):
                    self.file_path_var.set(msg[14:])
                elif msg.startswith("[VERIFY] "):
                    self.append_console(msg[9:])
                elif msg.startswith("[VERIFY_DONE] "):
                    status_text, color = msg[14:].rsplit("|", 1)
                    self.verify_result_label.configure(text=status_text, text_color=color)
                elif msg == "VERIFY_FINISHED":
                    self.spinner.pack_forget()
                    self.verify_button.configure(state="normal")
                    self.signer_path_entry.configure(state="normal")
                    self.append_console("--- VERIFICATION COMPLETED ---")
                else:
                    self.append_console(msg)
        except queue.Empty:
            pass
        self.after(100, self.process_queue)

    def start_signing(self):
        filepath = self.file_path_var.get().strip()
        ts_url = self.ts_url_var.get().strip()
        signer_path = self.signer_path_var.get().strip()

        if not filepath:
            self.append_console("[ERROR] No file selected.")
            return

        if not os.path.exists(filepath):
            self.append_console(f"[ERROR] File does not exist: {filepath}")
            return

        if not ts_url:
            self.append_console("[ERROR] Timestamp URL is required.")
            return

        is_jar = filepath.lower().endswith('.jar')
        alias = self.alias_var.get().strip()

        if is_jar and not alias:
            self.append_console("[ERROR] Certificate Alias is required for JAR files.")
            return

        # Disable UI
        self.sign_button.pack_forget()
        self.spinner.pack()
        self.spinner.start()
        self.browse_button.configure(state="disabled")
        self.ts_entry.configure(state="disabled")
        self.signer_path_entry.configure(state="disabled")
        self.alias_entry.configure(state="disabled")

        self.console_textbox.configure(state="normal")
        self.console_textbox.delete("1.0", tk.END)
        self.console_textbox.configure(state="disabled")

        self.append_console(f"Starting signing process for: {filepath}")

        # Run in thread
        threading.Thread(target=self.run_signing_command, args=(filepath, ts_url, is_jar, alias, signer_path), daemon=True).start()

    def run_signing_command(self, filepath, ts_url, is_jar, alias, signer_path):
        try:
            date_str = datetime.datetime.now().strftime("%Y%m%d")
            base, ext = os.path.splitext(filepath)
            new_filepath = f"{base}_signed_{date_str}{ext}"
            
            try:
                shutil.copy2(filepath, new_filepath)
                self.queue.put(f"[INFO] Created copy: {os.path.basename(new_filepath)}")
                filepath = new_filepath
            except Exception as e:
                self.queue.put(f"[ERROR] Failed to create copy: {e}")
                self.queue.put("FINISHED")
                return

            if is_jar:
                # Create token.cfg
                token_cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token.cfg")
                with open(token_cfg_path, "w") as f:
                    f.write("name = SafeNet\n")
                    f.write("library = C:\\WINDOWS\\System32\\eTPKCS11.dll\n")
                
                self.queue.put(f"[INFO] Generated {token_cfg_path}")

                jarsigner_exe = signer_path if "jarsigner" in signer_path.lower() else self.find_executable("jarsigner")
                cmd = [
                    jarsigner_exe,
                    "-keystore", "NONE",
                    "-storetype", "PKCS11",
                    "-providerClass", "sun.security.pkcs11.SunPKCS11",
                    "-providerArg", "token.cfg",
                    "-tsa", ts_url,
                    filepath,
                    alias
                ]
            else:
                signtool_exe = signer_path if signer_path else self.find_executable("signtool")
                cmd = [
                    signtool_exe, "sign",
                    "/a",
                    "/tr", ts_url,
                    "/td", "sha256",
                    "/fd", "sha256",
                    "/v", filepath
                ]

            self.queue.put(f"[EXEC] {' '.join(cmd)}")
            
            # Use subprocess.Popen to read stdout and stderr continuously
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, # Merge stderr into stdout
                text=True,
                bufsize=1, # Line buffered
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )

            for line in iter(process.stdout.readline, ''):
                self.queue.put(line.strip())

            process.stdout.close()
            return_code = process.wait()

            if return_code != 0:
                self.queue.put(f"[ERROR] Process exited with code {return_code}")
            else:
                self.queue.put("[SUCCESS] Signed successfully.")
                self.queue.put(f"[UPDATE_PATH] {filepath}")
                
                # Recalculate hash for the signed file
                try:
                    with open(filepath, "rb") as f:
                        file_hash = hashlib.sha256()
                        while chunk := f.read(8192):
                            file_hash.update(chunk)
                    self.queue.put(f"[HASH] {file_hash.hexdigest()}")
                except Exception as e:
                    self.queue.put(f"[ERROR] Could not recalculate hash: {e}")

        except FileNotFoundError as e:
            self.queue.put(f"[ERROR] Executable not found. Ensure signtool/jarsigner is in PATH. Details: {e}")
        except Exception as e:
            self.queue.put(f"[ERROR] An unexpected error occurred: {e}")
        finally:
            self.spinner.stop()
            self.queue.put("FINISHED")

    def start_verifying(self):
        filepath = self.file_path_var.get().strip()
        expected_hash = self.expected_hash_var.get().strip()
        signer_path = self.signer_path_var.get().strip()

        if not filepath:
            self.append_console("[ERROR] No file selected to verify.")
            return

        if not os.path.exists(filepath):
            self.append_console(f"[ERROR] File does not exist: {filepath}")
            return

        is_jar = filepath.lower().endswith('.jar')

        self.verify_button.configure(state="disabled")
        self.signer_path_entry.configure(state="disabled")
        self.spinner.pack()
        self.spinner.start()
        self.verify_result_label.configure(text="Verification Result: Verifying...", text_color="white")

        threading.Thread(target=self.run_verification_command, args=(filepath, expected_hash, is_jar, signer_path), daemon=True).start()

    def run_verification_command(self, filepath, expected_hash, is_jar, signer_path):
        try:
            # 1. Hash Validation
            hash_match = True
            current_hash = ""
            if expected_hash:
                try:
                    with open(filepath, "rb") as f:
                        file_hash = hashlib.sha256()
                        while chunk := f.read(8192):
                            file_hash.update(chunk)
                    current_hash = file_hash.hexdigest()
                    if current_hash.lower() == expected_hash.lower():
                        self.queue.put("[VERIFY] Hash Match: SUCCESS")
                    else:
                        self.queue.put("[VERIFY] Hash Match: FAILED (Hashes do not match)")
                        hash_match = False
                except Exception as e:
                    self.queue.put(f"[VERIFY] Hash calculation failed: {e}")
                    hash_match = False

            # 2. Digital Signature Verification
            self.queue.put("[VERIFY] [INFO] Starting signature verification...")
            if is_jar:
                jarsigner_exe = signer_path if "jarsigner" in signer_path.lower() else self.find_executable("jarsigner")
                cmd = [jarsigner_exe, "-verify", "-verbose", filepath]
            else:
                signtool_exe = signer_path if signer_path else self.find_executable("signtool")
                cmd = [signtool_exe, "verify", "/pa", "/v", filepath]

            self.queue.put(f"[VERIFY] [EXEC] {' '.join(cmd)}")
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )

            signature_valid = False
            for line in iter(process.stdout.readline, ''):
                line_str = line.strip()
                self.queue.put(f"[VERIFY] {line_str}")
                # Simple check for success messages in output
                if "Successfully verified" in line_str or "jar verified." in line_str or "Number of files successfully Verified: 1" in line_str:
                    signature_valid = True

            process.stdout.close()
            return_code = process.wait()

            # signtool verify returns 0 on success. jarsigner returns 0 on success.
            if return_code == 0 or signature_valid:
                sig_result = "Signature Valid"
                color = "#00FF00" if hash_match else "orange"
            else:
                sig_result = "Signature Invalid"
                color = "red"
                
            final_status = f"Verification Result: {sig_result}"
            if expected_hash:
                final_status += " | Hash: " + ("Match" if hash_match else "Mismatch")

            self.queue.put(f"[VERIFY_DONE] {final_status}|{color}")

        except Exception as e:
            self.queue.put(f"[VERIFY] Verification error: {e}")
            self.queue.put("[VERIFY_DONE] Verification Result: Error|red")
        finally:
            self.spinner.stop()
            self.queue.put("VERIFY_FINISHED")

    def find_executable(self, name):
        path = shutil.which(name)
        if path:
            return path
        
        if name.lower() == "signtool":
            patterns = [
                r"C:\Program Files\Michael Morten Sonne\SignToolGUI\Tools\signtool.exe",
                r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\signtool.exe",
                r"C:\Program Files (x86)\Windows Kits\10\bin\*\x86\signtool.exe",
                r"C:\Program Files (x86)\Windows Kits\8.1\bin\x64\signtool.exe",
                r"C:\Program Files\Windows Kits\10\bin\*\x64\signtool.exe",
            ]
            for pattern in patterns:
                matches = glob.glob(pattern)
                if matches:
                    # Sort to get the latest version (e.g., 10.0.22621.0 > 10.0.19041.0)
                    return sorted(matches)[-1]
                    
        if name.lower() == "jarsigner":
            patterns = [
                r"C:\Program Files\Java\jdk*\bin\jarsigner.exe",
                r"C:\Program Files (x86)\Java\jdk*\bin\jarsigner.exe",
            ]
            for pattern in patterns:
                matches = glob.glob(pattern)
                if matches:
                    return sorted(matches)[-1]

        return name

if __name__ == "__main__":
    app = CodeSignerApp()
    app.mainloop()
